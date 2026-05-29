import psycopg2


class PostgreSQLService:
    
    instance = None
    def __new__ (cls,*args,**kwargs):
        if cls.instance is None:
            cls.instance = psycopg2.connect(
                host=kwargs.get('host'),
                user=kwargs.get('username'),
                password=kwargs.get('password'),
                database=kwargs.get('database')
            )
        return cls.instance
    
    