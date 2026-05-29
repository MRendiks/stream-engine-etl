from loguru import logger
from psycopg2.extras import RealDictCursor
from component.input.driver import InputDriver
from service import Service


class PostgreSqlDriver(InputDriver):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert 'host' in kwargs
        assert 'database' in kwargs
        assert 'user' in kwargs
        assert 'password' in kwargs
        assert 'table_name' in kwargs
        self.table_name = kwargs.get('table_name')
        self.connection = Service.postgres_service(
            host=kwargs.get('host'),
            database=kwargs.get('database'),
            user=kwargs.get('user'),
            password=kwargs.get('password')
        )
    
    def __iter__(self):
        while True:
            try:
                conn = self.connection
                cursor = conn.cursor(cursor_factory=RealDictCursor)
                cursor.execute(f"SELECT * FROM {self.table_name}")
                rows = cursor.fetchall()
                cursor.close()
                conn.close()
                yield rows
            except Exception as e:
                logger.error(f"An error occurred while fetching data from PostgreSQL: {e}")
                self.exception_handler(action='error', error=e)
            
    def exception_handler(self, **kwargs):
        action = kwargs.get('action')
        if action == 'error':
            error = kwargs.get('error')
            logger.error(f"Error encountered: {str(error)}")
        else:
            logger.warning(f"Unhandled action in exception handler: {action}")

    def close(self):
        pass
