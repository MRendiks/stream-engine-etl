import copy

from greenstalk import Client


class BeanstalkService:

    instance = None

    def __new__(cls, *args, **kwargs):
        if not hasattr(cls, 'instance'):
            cls.instance = Client((kwargs.get('bs_host'),kwargs.get('bs_port',11300)))
        return cls.instance

