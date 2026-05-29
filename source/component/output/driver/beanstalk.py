import json
from typing import Any
from greenstalk import Client, DEFAULT_PRIORITY
from loguru import logger
from component.output.driver import OutputDriver


class BeanstalkOutputDriver(OutputDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "host" in kwargs, "host argument must be provided"
        assert "tube" in kwargs, "tube argument must be provided"

        self.beanstalk = Client((kwargs.get('host'), kwargs.get('port', 11300)), use=kwargs.get('tube'))
        self.priority = kwargs.get('priority', DEFAULT_PRIORITY)

    def put(self, data: Any):
        self.beanstalk.put(json.dumps(data, default=str).encode('utf-8'), ttr=3600, priority=self.priority)

    def before_exit(self):
        pass
