from abc import ABC, abstractmethod


class InputDriver(ABC):
    def __init__(self, *args, **kwargs):
        pass

    def __iter__(self):
        pass

    @abstractmethod
    def close(self):
        pass

    @abstractmethod
    def exception_handler(self):
        pass
