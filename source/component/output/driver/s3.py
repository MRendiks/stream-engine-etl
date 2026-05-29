import json
from typing import Any

import s3fs

from component.output.driver import OutputDriver


class S3OutputDriver(OutputDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "endpoint" in kwargs, "endpoint argument must be provided"
        assert "access_key" in kwargs, "topic argument must be provided"
        assert "secret_key" in kwargs, "secret_key argument must be provided"
        assert "bucket" in kwargs, "bucket argument must be provided"
        assert "path" in kwargs, "path argument must be provided"
        assert "filename" in kwargs, "filename argument must be provided"

        self.filetype = kwargs.get("filetype", "txt")
        self.filename = kwargs['filename']
        self.mode = kwargs.get("mode", "w")

        self.bucket = kwargs['bucket']
        self.path = kwargs['path']

        self.ignore_if_exists = kwargs.get("ignore_if_exists", False)

        self.fs = s3fs.S3FileSystem(
            endpoint_url=kwargs['endpoint'],
            key=kwargs['access_key'],  # Replace with your AWS Access Key
            secret=kwargs['secret_key']  # Replace with your AWS Secret Key
        )

    def put(self, data: Any):
        path = self.path
        if isinstance(self.path, dict):
            if self.path['type'] == "data":
                path = data[self.path['value']]

        sub_path = f"{self.bucket}/{path}"

        filename = self.filename['value']
        if self.filename['type'] == "data":
            filename = data[self.filename['value']]

        file_path = f"{sub_path}/{filename}.{self.filetype}"

        write_data = json.dumps(data, default=str)
        if self.mode == "a":
            write_data = f"{write_data}\n"

        skip = False
        if self.ignore_if_exists and self.fs.exists(file_path):
            skip = True

        if not skip:
            # Open the file in append mode ('a') and write the new content
            with self.fs.open(file_path, mode=self.mode) as f:
                f.write(write_data)

    def before_exit(self):
        pass
