from builtins import staticmethod


class FilterDriverFactory:

    @staticmethod
    def create_input_driver(*args, **kwargs):
        if kwargs.get('type') == 'value':
            return FilterDriverFactory.create_value_driver(*args, **kwargs)
        elif kwargs.get('type') == 'date':
            return FilterDriverFactory.create_date_value_driver(*args, **kwargs)
        elif kwargs.get('type') == 'is_exists':
            return FilterDriverFactory.create_is_exists_value_driver(*args, **kwargs)
        elif kwargs.get('type') == 'ssdb':
            return FilterDriverFactory.create_ssdb_driver(*args, **kwargs)

    @staticmethod
    def create_value_driver(*args, **kwargs):
        from component.filter.driver.value import ValueFilterDriver
        return ValueFilterDriver(*args, **kwargs)

    @staticmethod
    def create_date_value_driver(*args, **kwargs):
        from component.filter.driver.value import DateValueFilterDriver
        return DateValueFilterDriver(*args, **kwargs)

    @staticmethod
    def create_is_exists_value_driver(*args, **kwargs):
        from component.filter.driver.value import IsExistsValueFilterDriver
        return IsExistsValueFilterDriver(*args, **kwargs)

    @staticmethod
    def create_ssdb_driver(*args, **kwargs):
        from component.filter.driver.ssdb import SSDBFilterDriver
        return SSDBFilterDriver(*args, **kwargs)
