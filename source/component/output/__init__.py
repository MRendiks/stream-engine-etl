from abc import abstractmethod
from typing import Any

import jmespath
from loguru import logger

from component.output.driver.factory import OutputDriverFactory


class Output:

    def __init__(self, *args, **kwargs):
        self.driver = OutputDriverFactory.create_output_driver(*args, **kwargs)
        self.source = kwargs.get("source")

    @abstractmethod
    def put(self, data: Any):
        try:
            if self.source is not None:
                data = jmespath.search(self.source, data)

            if data:
                if not isinstance(data, list):
                    data = [data]

                for datum in data:
                    self.driver.put(datum)
                    logger.info(f"Put id {datum.get('id', 'unknown')} into driver {self.driver.__class__}")
        except Exception as e:
            logger.error(f"Error put into {self.driver.__class__}, {e}")
            raise

    @abstractmethod
    def before_exit(self):
        self.driver.before_exit()
