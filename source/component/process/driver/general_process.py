import hashlib
from typing import Any
from loguru import logger
import dateparser
import jmespath
from helper import CustomFunction, mapping_builder

from component.process.driver import ProcessDriver


class ElasticSearchSuffixGenerator(ProcessDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        detail = kwargs["detail"]

        self.type = detail["type"]
        self.source = detail["source_field"]

        if self.type == "date":
            self.minimum_date = dateparser.parse(detail.get("minimum_date", "1970-01-01"))
            self.default_suffix = detail.get("default_suffix", "default")
            self.format = detail.get("format")
        elif self.type == "hashing":
            self.num_of_char = detail.get("last_num_of_char", 2)
        else:
            raise Exception("Elasticsearch suffix generator only accept ['date', 'modulus'] type")

    def process(self, data: Any):
        source_value = jmespath.search(self.source, data)
        if self.type == "date":
            source_value = dateparser.parse(source_value)
            source_value = source_value.replace(tzinfo=None)
            suffix = source_value.strftime(self.format)
            if source_value < self.minimum_date:
                suffix = self.default_suffix
        elif self.type == "hashing":
            hashing = hashlib.md5(source_value.encode()).hexdigest()
            suffix = hashing[-self.num_of_char:]
        else:
            raise Exception("Elasticsearch suffix generator only accept ['date', 'modulus'] type")

        data["suffix"] = suffix

        return data


class AdditionalInfoGenerator(ProcessDriver):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "detail" in kwargs, "detail argument must be provided"
        self.custom_options = jmespath.Options(custom_functions=CustomFunction())
        self.detail = kwargs["detail"]
        for detail in self.detail:
            assert "source" in detail or "value" in detail, "source/value argument must be provided in detail"

    def match(self, field, value, data):
        values = jmespath.search(field, data) or []

        if not isinstance(values, list):
            values = [values]

        if bool(list(set(values) & set(value))):
            return data

        return

    def process(self, data: Any):

        additional_info = {}
        for detail in self.detail:
            if detail.get('filter') and not self.match(detail['filter']['field'], detail['filter']['values'], data):
                continue
            value = detail["value"] if "value" in detail else jmespath.search(
                detail["source"], data, options=self.custom_options)
            if detail.get("field"):
                additional_info[detail["field"]] = value
            else:
                if isinstance(value, dict):
                    additional_info.update(value)
                else:
                    logger.warning(f"Data with type {type(value)} is not valid.")
        data.update(additional_info)

        return data


class HTTPRequestGeneralDriver(ProcessDriver):

    from service.http_request import HTTPRequestService

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "url" in kwargs, "url argument must be provided"
        assert "params_pattern" in kwargs, "params_pattern argument must be provided"
        assert "response_pattern" in kwargs, "response_pattern argument must be provided"
        self.url = kwargs["url"]
        self.params_pattern = mapping_builder(mapping=kwargs["params_pattern"])
        self.response_pattern = mapping_builder(mapping=kwargs["response_pattern"])
        self.request_method = kwargs.get("request_method", "get")
        self.custom_options = jmespath.Options(custom_functions=CustomFunction())

    def process(self, data: Any):
        params = jmespath.search(self.params_pattern, data, options=self.custom_options)
        if self.request_method == "get":
            response = HTTPRequestGeneralDriver.HTTPRequestService.get_request(url=self.url, params=params)
        else:
            response = HTTPRequestGeneralDriver.HTTPRequestService.post_request(url=self.url, payload=params)

        data.update(jmespath.search(self.response_pattern, response, options=self.custom_options))

        return data


class RemoveDataDriver(ProcessDriver):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "fields" in kwargs, "fields argument must be provided"
        self.fields = kwargs["fields"]

    def process(self, data: Any):
        for field in self.fields:
            data.pop(field, None)

        return data
