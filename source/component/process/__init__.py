from typing import Any

from component.process.driver.factory import ProcessDriverFactory


class Process:

    def __init__(self, *args, **kwargs):
        self.driver = ProcessDriverFactory.create_process_driver(*args, **kwargs)

    def process(self, data: Any):
        return self.driver.process(data)
