import copy
from typing import Any

import jmespath
from elasticsearch import Elasticsearch
from loguru import logger
from component.process.driver import ProcessDriver


class PercolatorTaggingProcessDriver(ProcessDriver):

    data = list()

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "hosts" in kwargs, "hosts must be provided"
        assert "index" in kwargs, "index must be provided"
        assert "document_pattern" in kwargs, "document_pattern must be provided"
        
        self.es = Elasticsearch(hosts=[kwargs.get("hosts")])
        self.index = kwargs.get('index')
        self.document_pattern = kwargs["document_pattern"]
        self.bulk_num = kwargs.get("bulk_num", 1)
        self.filter_query = kwargs.get("filter_query", [])
        self.add_info = kwargs.get("add_info", {})
        self.percolate_field = kwargs.get('percolate_field',"query")

        filter_query = kwargs.get("filter_query", [])
        assert isinstance(filter_query, list), "filter_query params must be list"

        self.percolate_query = {
            "percolate": {
                "field": kwargs.get("percolate_field", "query"),
                "documents": []
            }
        }
        filter_query.append(self.percolate_query)
        self.body = {
            "query": {
                "bool": {
                    "filter": filter_query
                }
            },
            "size": 10000
        }

        exclude_fields = kwargs.get("exclude_fields")
        if exclude_fields:
            self.body["_source"] = {"excludes": exclude_fields}

    def process(self, data: Any):
        try:
            self.data.append(data)
            if len(self.data) >= self.bulk_num:
                logger.info(
                    f"Tagging {len(self.data)} documents with ids {jmespath.search('[].id', self.data)} using percolator")
                percolate_docs = [jmespath.search(self.document_pattern, d) for d in self.data]

                self.percolate_query["percolate"]["documents"] = percolate_docs
                search = self.es.search(body=self.body, index=self.index)
                topics = jmespath.search("hits.hits[]", search)

                for topic in topics:
                    for doc_idx in topic.get("fields").get("_percolator_document_slot", []):
                        selected_doc: dict = self.data[doc_idx]
                        if self.add_info:
                            if self.add_info["target_field"] not in selected_doc:
                                selected_doc[self.add_info["target_field"]] = []

                            selected_doc[self.add_info["target_field"]].append(topic["_source"])

                result = copy.copy(self.data)
                self.data = list()

                return result

            return
        except Exception as e:
            logger.error(e)
            raise
