from component.filter.driver.factory import FilterDriverFactory


class Filter:
    def __init__(self, *args, **kwargs):
        self.driver = FilterDriverFactory.create_input_driver(*args, **kwargs)

    def filter(self, data):
        return self.driver.filter(data)
