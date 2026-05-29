from sqlalchemy import MetaData,Table
from sqlalchemy.orm import Session
from service import Service
from service import MySQLService
from loguru import logger

from component.input.driver import InputDriver


class MySqlInputDriver(InputDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert 'table_name' in kwargs
        assert 'host' in kwargs
        assert 'user' in kwargs
        assert 'password' in kwargs
        assert 'database' in kwargs
        
        self.table_name = kwargs.get('table_name')
        self.connection = Service.mysql_service(
            host=kwargs.get('host'),
            user=kwargs.get('user'),
            password=kwargs.get('password'),
            database=kwargs.get('database')
        )
        self.metadata = MetaData()
        self.metadata.reflect(bind=self.connection)
        self.session: Session = MySQLService.get_session()
        self.table = Table(self.table_name,self.metadata,autoload_with=self.session.bind)

    def __iter__(self):
        try:
            data = self.session.query(self.table).all()
            if not data:
                logger.info('No Data Here')
                return
            for row in data:
                datas = {column.name: getattr(row, column.name) for column in self.table.columns}
                logger.debug(datas)
                yield data 
        except Exception as e:
            logger.error(f"Unexpected error: {str(e)}")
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
