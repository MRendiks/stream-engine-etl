from pymongo import MongoClient
from threading import Lock
from helper import get_md5


class MongoDB:
    _instance = {}
    _lock = Lock()

    def __new__(cls, *args, **kwargs):

        key = get_md5(f'{kwargs["uri"]}{kwargs["database_name"]}')
        if key not in cls._instance:
            with cls._lock:
                cls._instance[key] = super(MongoDB, cls).__new__(cls)
                cls._instance[key]._initialize(*args, **kwargs)
        return cls._instance[key]

    def _initialize(self, uri="mongodb://localhost:27017", database_name="default_db", uri_mode=None):
        if not uri_mode:
            uri = uri + f"?authSource={database_name}&retryWrites=true&w=majority"
        self.client = MongoClient(uri)
        self.database = self.client[database_name]

    def get_database(self):
        return self.database

# Usage example:
# mongo_instance = MongoDBSingleton(uri="mongodb://localhost:27017", database_name="my_database")
# db = mongo_instance.get_database()