from elasticsearch import Elasticsearch
from typing import Any
from elasticsearch7 import Elasticsearch as Elasticsearch7

from helper import get_md5


class ElasticSearchService:

    _instance = {}

    def __new__(cls, *args, **kwargs):
        assert "hosts" in kwargs, "hosts is required to connect to Elasticsearch"

        # cek parameter for bypass singleton
        if kwargs.get("new_connection"):
            return Elasticsearch(kwargs["hosts"])

        key = get_md5(kwargs["hosts"])
        if key not in cls._instance:
            cls._instance[key] = Elasticsearch(kwargs["hosts"])

        return cls._instance[key]

    @staticmethod
    def search_index(index: str, body: Any):
        es = Elasticsearch7(hosts="http://192.168.180.190:5200")
        try:
            return es.search(index=index, body=body)
        except Exception as e:
            raise Exception(f"Error searching index {index}: {str(e)}")
