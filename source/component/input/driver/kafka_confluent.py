import json
from loguru import logger

from confluent_kafka import Consumer, KafkaError, KafkaException
from component.input.driver import InputDriver


class KafkaConfluentInputDriver(InputDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert 'bootstrap_servers' in kwargs
        assert 'topic' or 'topics' in kwargs

        conf = {
            'bootstrap.servers': kwargs.get('bootstrap_servers'),
            'group.id': kwargs.get('group_id', 'default'),
            'auto.offset.reset': kwargs.get('offset', 'earliest'),
            'enable.auto.commit': str(kwargs.get('enable_auto_commit', 'true')).lower()
        }

        topics = kwargs.get('topic', kwargs.get('topics'))
        if isinstance(topics, str):
            topics = [topic.strip() for topic in topics.split(',')]

        self.consumer = Consumer(conf)
        self.consumer.subscribe(topics)

    def __iter__(self):
        while True:
            msg = self.consumer.poll(timeout=1.0)
            if msg is None: continue

            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    # End of partition event
                    logger.error('%% %s [%d] reached end at offset %d\n' % (msg.topic(), msg.partition(), msg.offset()))
                elif msg.error():
                    raise KafkaException(msg.error())
            else:
                data = json.loads(msg.value().decode('utf-8'))
                data['_topic'] = msg.topic()
                yield data

    def close(self):
        self.consumer.close()

    def exception_handler(self, **kwargs):
        pass
