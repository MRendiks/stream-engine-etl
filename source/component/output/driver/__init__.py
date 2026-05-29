from abc import ABC, abstractmethod
from typing import Any


class OutputDriver(ABC):

    def __init__(self, *args, **kwargs):
        pass

    @abstractmethod
    def put(self, data: Any):
        pass

    @abstractmethod
    def before_exit(self):
        pass
