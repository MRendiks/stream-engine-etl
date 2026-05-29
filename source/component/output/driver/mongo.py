from typing import Any

from pymongo import MongoClient

from component.output.driver import OutputDriver


class MongoOutputDriver(OutputDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "uri" in kwargs, "uri argument must be provided"
        assert "database" in kwargs, "database argument must be provided"
        assert "collection" in kwargs, "collection argument must be provided"

        self.uri = kwargs["uri"]
        self.database = kwargs['database']
        self.collection = kwargs['collection']

        self.is_upsert = kwargs.get("is_upsert", True)
        self.field_id = kwargs.get("field_id", "id")

        self.mongo = MongoClient(self.uri)

    def put(self, data: Any):
        data["_id"] = data[self.field_id]
        if self.is_upsert:
            _id = data.pop("_id")
            self.mongo[self.database][self.collection].update_one({"_id": _id}, {"$set": data}, upsert=True)
        else:
            self.mongo[self.database][self.collection].insert_one(data)

    def before_exit(self):
        pass
