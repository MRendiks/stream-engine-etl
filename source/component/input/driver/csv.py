import csv

import requests
from loguru import logger

from component.input.driver import InputDriver


class CSVInputDriver(InputDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "path" in kwargs or "url" in kwargs, "path or url params must be provided"
        if kwargs.get("path"):
            self.csv_rows = self.read_local_csv(kwargs['path'], kwargs.get("fieldnames"), kwargs.get("delimiter", ';'))
        else:
            self.csv_rows = self.read_online_csv(kwargs['url'], kwargs.get("fieldnames"), kwargs.get("delimiter", ';'))

    @staticmethod
    def read_local_csv(path, fieldnames, delimiter):
        try:
            rows_result = list()
            with open(path) as f:
                rows = csv.DictReader(f, fieldnames=fieldnames, delimiter=delimiter,)
                rows_result.extend([row for row in rows])
            return rows_result
        except Exception as e:
            raise Exception(f"Error read csv from path {path}, {e}")

    @staticmethod
    def read_online_csv(url, fieldnames, delimiter):
        try:
            with requests.Session() as client:
                response = client.get(url)
                response.raise_for_status()

                rows = csv.DictReader(response.text, fieldnames=fieldnames, delimiter=delimiter)
                return rows
        except Exception as e:
            raise Exception(f"Error read csv from url {url}, {e}")

    def __iter__(self):
        for row in self.csv_rows:
            try:
                yield row
            except Exception as e:
                logger.error(str(e))

    def exception_handler(self, **kwargs):
        pass

    def close(self):
        pass
