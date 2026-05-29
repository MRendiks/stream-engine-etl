import json
from typing import Any

import jmespath

from component.output.driver import OutputDriver
from helper import get_custom_function, is_filtered
from service import Service


class KafkaOutputDriver(OutputDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "bootstrap_servers" in kwargs, "bootstrap_server argument must be provided"
        assert "topic" in kwargs, "topic argument must be provided"
        self.topic = kwargs.get('topic')
        self.kafka = Service.kafka_producer(
            bootstrap_servers=kwargs.get('bootstrap_servers'),
            value_serializer=lambda v: json.dumps(v).encode()
        )
        self.filter = kwargs.get("filter")
        self.jmespath_options = get_custom_function(**kwargs)

    def put(self, data: Any):
        filtered = is_filtered(self.filter, data, self.jmespath_options)
        if not filtered:
            self.kafka.send(self.topic, data)

    def before_exit(self):
        pass
