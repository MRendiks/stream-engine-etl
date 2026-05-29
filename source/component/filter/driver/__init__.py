from abc import ABC, abstractmethod


class FilterDriver(ABC):
    def __init__(self, *args, **kwargs):
        pass

    @abstractmethod
    def filter(self, data):
        pass
