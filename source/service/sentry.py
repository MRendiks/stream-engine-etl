import sentry_sdk


class SentryService:

    instance = None

    def __new__(cls, *args, **kwargs):
        if cls.instance is None:
            cls.instance = sentry_sdk.init(
                dsn=kwargs.get('dsn'),
                traces_sample_rate=1.0,
                profiles_sample_rate=1.0,
            )

        return cls.instance
