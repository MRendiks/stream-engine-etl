import json

import dateparser
from kafka import KafkaConsumer
from loguru import logger
from component.input.driver import InputDriver
from helper import convert_date_to_timezone


class KafkaInputDriver(InputDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert 'bootstrap_servers' in kwargs
        assert 'topic' or 'topics' in kwargs

        self.kafka_conf = {
            'bootstrap_servers': kwargs.get('bootstrap_servers'),
            'group_id': kwargs.get('group_id', 'default'),
            'auto_offset_reset': kwargs.get('offset', kwargs.get('auto_offset_reset', 'earliest')),
            'enable_auto_commit': kwargs.get('enable_auto_commit', True),
            'max_poll_records': kwargs.get('max_poll_records', 500),
            'session_timeout_ms': kwargs.get('session_timeout_ms', 300000)
        }

        topics = kwargs.get('topic', kwargs.get('topics'))
        if isinstance(topics, str):
            topics = [topic.strip() for topic in topics.split(',')]

        self.consumer = KafkaConsumer(
            bootstrap_servers=self.kafka_conf['bootstrap_servers'],
            group_id=self.kafka_conf['group_id'],
            auto_offset_reset=self.kafka_conf['auto_offset_reset'],
            enable_auto_commit=self.kafka_conf['enable_auto_commit'],
            value_deserializer=lambda x: json.loads(x.decode('utf-8')),
            max_poll_records=self.kafka_conf['max_poll_records'],
            session_timeout_ms=self.kafka_conf['session_timeout_ms']
        )
        self.consumer.subscribe(topics)

    def __iter__(self):
        for message in self.consumer:
            try:
                if message.value is None:
                    logger.info('Received empty message')
                    continue

                _timestamp = dateparser.parse(str(message.timestamp)).strftime("%Y-%m-%d %H:%M:%S")
                data = message.value
                data['_topic'] = message.topic
                data['_kafka_timestamp_utc_str'] = _timestamp
                data['_kafka_timestamp_utc'] = message.timestamp
                yield data
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                self.exception_handler(action='error', error=e)

    def close(self):
        pass

    def exception_handler(self, **kwargs):
        pass
