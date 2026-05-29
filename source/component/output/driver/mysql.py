from sqlalchemy import Table, MetaData
from sqlalchemy.orm import Session
from sqlalchemy.exc import NoSuchTableError
from typing import Any

from component.output.driver import OutputDriver
from service import Service
from service import MySQLService

from loguru import logger


class MySqlOutputDriver(OutputDriver):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "host" in kwargs, "host argument must be provided"
        assert "user" in kwargs, "user argument must be provided"
        assert "password" in kwargs, "password argument must be provided"
        assert "database" in kwargs, "database argument must be provided"
        assert "table_name" in kwargs, "table_name argument must be provided"
        self.table_name = kwargs.get('table_name')
        self.connection = Service.mysql_service(
            host=kwargs.get('host'),
            user=kwargs.get('user'),
            password=kwargs.get('password'),
            database=kwargs.get('database')
        )
        self.session: Session = MySQLService.get_session()
        self.metadata = MetaData()
        self.metadata.reflect(bind=self.connection)
        try:
            self.table = Table(self.table_name, self.metadata, autoload_with=self.connection)
        except NoSuchTableError:
            logger.info(f"Table '{self.table_name}' does not exist")

    def put(self, data: Any):
        with self.session.begin():
            stmt = self.table.insert().values(**data)
            logger.info(f'successfully insert data :{stmt}')
            self.session.execute(stmt)

    def before_exit(self):
        pass
