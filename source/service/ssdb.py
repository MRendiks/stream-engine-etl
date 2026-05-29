from redis import StrictRedis


class SSDBService:

    instance = None

    def __new__(cls, *args, **kwargs):
        if cls.instance is None:
            cls.instance = StrictRedis(host=kwargs.get("ssdb_host"), port=kwargs.get("ssdb_port"))

        return cls.instance
