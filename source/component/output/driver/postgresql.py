from typing import Any
from component.output.driver import OutputDriver
from service.postgresql import get_db_session, upsert_table
from service import Service


class PostgresqlOutputDriver(OutputDriver):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "url" in kwargs, "url is required to connect to Postgresql"
        assert "table" in kwargs, "table is required for Postgresql"

        self.kwargs = kwargs

    def put(self, data: Any):
        engine = Service.postgresql_service(url=self.kwargs["url"])
        with get_db_session(engine) as db_session:
            upsert_table(db_session, self.kwargs["table"], data, schema=self.kwargs.get("schema", "public"))
            db_session.commit()

    def before_exit(self):
        pass
