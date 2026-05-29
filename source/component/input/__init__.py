from component.input.driver.factory import InputDriverFactory


class Input:
    def __init__(self, *args, **kwargs):
        self.driver = InputDriverFactory.create_input_driver(*args, **kwargs)

    def __iter__(self):
        yield from self.driver

    def close(self):
        self.driver.close()

    def exception_handler(self, *args, **kwargs):
        self.driver.exception_handler(*args, **kwargs)
