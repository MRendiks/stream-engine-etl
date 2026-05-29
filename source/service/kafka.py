import copy

from kafka import KafkaProducer


class KafkaProducerService:

    instance = None

    def __new__(cls, *args, **kwargs):
        if cls.instance is None:
            configs = copy.deepcopy(KafkaProducer.DEFAULT_CONFIG)
            configs.update(kwargs)
            cls.instance = KafkaProducer(**kwargs)

        return cls.instance
