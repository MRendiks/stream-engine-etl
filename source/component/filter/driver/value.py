import datetime

import dateparser
import jmespath
from loguru import logger
from helper import get_custom_function
from component.filter.driver import FilterDriver


class ValueFilterDriver(FilterDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        assert ("values" in kwargs and isinstance(kwargs["values"], list)) or "exist" in kwargs, \
            "values or exist argument is required"
        assert "field" in kwargs, "field argument is required"
        self.field = kwargs.get("field")
        self.values = kwargs.get("values")
        self.exist = kwargs.get("exist", False)
        self.negation = kwargs.get("negation", False)
        self.jmespath_options = get_custom_function(**kwargs)

    def filter(self, data):
        if self.exist:
            if bool(jmespath.search(self.field, data, options=self.jmespath_options)):
                return data
        else:
            values = jmespath.search(self.field, data, options=self.jmespath_options) or []

            if not isinstance(values, list):
                values = [values]

            check = bool(list(set(values) & set(self.values)))
            if self.negation:
                check = not check
            if check:
                # logger.info(f"{self.__class__} filtered field {self.field}:{values} by value {self.values}")
                return data
            # else:
            #     logger.info(f"{self.__class__} filter not match {self.field}:{values} by value {self.values}")

        return


class IsExistsValueFilterDriver(FilterDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        assert "field" in kwargs, "field argument is required"
        self.field = kwargs.get("field")

    def filter(self, data):
        if jmespath.search(self.field, data):
            return data

        return


class DateValueFilterDriver(FilterDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        assert "date_field" in kwargs
        assert "lte" in kwargs or "gte" in kwargs

        self.date_field = kwargs.get("date_field")
        self.lte = kwargs.get("lte")
        self.gte = kwargs.get("gte")

    def filter(self, data):
        value = jmespath.search(self.date_field, data)

        assert isinstance(value, str) or isinstance(value, datetime.datetime)

        valid_lte = True
        if self.lte:
            valid_lte = dateparser.parse(value) <= dateparser.parse(self.lte)

        valid_gte = True
        if self.gte:
            valid_gte = dateparser.parse(value) >= dateparser.parse(self.gte)

        if valid_gte and valid_lte:
            return data

        logger.info(f"{value} filtered by date value lte: {self.lte} and gte: {self.gte}")
        return
