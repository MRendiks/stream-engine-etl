import jmespath
import copy
from service import Service
from component.process.driver import ProcessDriver
from helper import get_custom_function, mapping_builder


class ElasticsearchProcessDDriver(ProcessDriver):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "hosts" in kwargs, "hosts parameter must be provided"
        assert "index" in kwargs, "index parameter must be provided"
        assert "query" in kwargs, "query parameter must be provided"
        self.hosts = kwargs["hosts"]
        self.index = kwargs["index"]
        self.suffix = kwargs.get('suffix')
        self.query = kwargs['query']
        self.mode = kwargs.get('mode', 'search')
        self.is_jmespath_query = kwargs.get("is_jmespath_query", True)
        self.additional_field = kwargs.get('additional_field', 'search_elastic')
        self.mapping = mapping_builder(kwargs.get("mapping"), kwargs.get("initial_pattern"))
        self.jmespath_options = get_custom_function(**kwargs)

    def process(self, data: any):
        if self.is_jmespath_query:
            query = mapping_builder(self.query)
            query = jmespath.search(query, data, options=self.jmespath_options)
        else:
            query = copy.copy(self.query)

        index = copy.copy(self.index)
        if self.suffix:
            suffix = jmespath.search(self.suffix, data, options=self.jmespath_options)
            index = f"{index}-{suffix}"

        if self.mode == "count":
            response = Service().elasticsearch(hosts=self.hosts).count(index=index, body=query)
        else:
            response = Service().elasticsearch(hosts=self.hosts).search(index=index, body=query)

        data[self.additional_field] = jmespath.search(self.mapping, response, options=self.jmespath_options) if self.mapping else response
        return data