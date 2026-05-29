import sqlalchemy
from sqlalchemy.orm import sessionmaker

class MySQLService:
    instance = None

    def __new__(cls, *args, **kwargs):
        if cls.instance is None:
            engine_url = f"mysql+mysqlconnector://{kwargs.get('user')}:{kwargs.get('password')}@"f"{kwargs.get('host')}/{kwargs.get('database')}"
            cls.instance = sqlalchemy.create_engine(engine_url)
            cls.Session = sessionmaker(bind=cls.instance)
        return cls.instance

    @classmethod
    def get_session(cls):
        return cls.Session()
