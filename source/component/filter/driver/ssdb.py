import jmespath
from loguru import logger

from component.filter.driver import FilterDriver
from service import Service


class SSDBFilterDriver(FilterDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        assert "cache_name" in kwargs, "cache_name argument is required"
        assert "field" in kwargs, "field argument is required"
        self.field = kwargs.get("field")
        self.cache_name = kwargs.get("cache_name")
        self.ssdb_service = Service.ssdb(ssdb_host=kwargs.get("ssdb_host"), ssdb_port=kwargs.get("ssdb_port", "8888"))

    def filter(self, data):
        key = jmespath.search(self.field, data)
        if not self.ssdb_service.hexists(self.cache_name, key):
            self.ssdb_service.hset(self.cache_name, key, "1")
            return data

        logger.info(f"Data {key} exists in {self.cache_name} cache")
        return
