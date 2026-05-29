import json
import os
from loguru import logger
from helper.mapper import get_value
from component.output.driver import OutputDriver
from typing import Any


class FileOutputDriver(OutputDriver):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert 'path' in kwargs, 'for output to file, param "path" is required'
        self.path = kwargs.get("path")

    def put(self, data: Any):
        path_folder = self.path.split("/")[:-1]
        if not os.path.exists("/".join(path_folder)):
            os.makedirs("/".join(path_folder))
            print("The new directory has been created!")
        file = open(self.path, "a")
        file.write(json.dumps(data))
        file.close()
        logger.info(f"Success put data to file")

    def before_exit(self):
        pass
