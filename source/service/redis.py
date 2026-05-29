from redis import StrictRedis


class RedisService:

    instance = None

    def __new__(cls, *args, **kwargs):
        if cls.instance is None:
            cls.instance = StrictRedis(host=kwargs.get("host"), port=kwargs.get("port"), db=kwargs.get('db'),
                                       password=kwargs.get('password'))

        return cls.instance
