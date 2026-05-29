from psycopg2.extras import RealDictCursor
from typing import Any
from component.output.driver import OutputDriver
from service import Service
from loguru import logger


class PostgreSqlOutputDriver(OutputDriver):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert 'host' in kwargs
        assert 'database' in kwargs
        assert 'username' in kwargs
        assert 'password' in kwargs
        assert 'table_name' in kwargs
        self.connection = Service.postgres_service(
            host=kwargs.get('host'),
            username=kwargs.get('username'),
            password=kwargs.get('password'),
            database=kwargs.get('database')
        )
        self.table_name = kwargs.get('table_name')
        self.upsert = kwargs.get("upsert", False)
        self.pk = kwargs.get("pk", "id")
        self.data_to_update = kwargs.get("data_to_update")

        if kwargs.get("schema"):
            self.table_name = f"{kwargs['schema']}.{self.table_name}"

    def put(self, data: Any):
        connection = self.connection
        cursor = connection.cursor(cursor_factory=RealDictCursor)
        try:
            columns = ', '.join(data.keys())
            values = ', '.join([f"%({key})s" for key in data.keys()])
            query = f"INSERT INTO {self.table_name} ({columns}) VALUES ({values})"
            if self.upsert:
                if not self.data_to_update:
                    self.data_to_update = [c for c in data.keys() if c != self.pk]
                excluded_cols = ", ".join(f"EXCLUDED.{c}" for c in self.data_to_update)
                query += f"""ON CONFLICT ({self.pk})
                             DO UPDATE SET ({", ".join(self.data_to_update)}) = 
                             ({excluded_cols})"""

            cursor.execute(query, data)
            connection.commit()

            logger.info(f"Successfully inserted data: {data}")
        except Exception:
            connection.rollback()
            raise
        finally:
            cursor.close()

    def before_exit(self):
        pass
