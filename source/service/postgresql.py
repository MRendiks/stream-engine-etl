import time
from geoalchemy2 import Geography
from helper import get_md5
from sqlalchemy.exc import OperationalError
from sqlalchemy import create_engine, Table, MetaData
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager

metadata = MetaData() # Container for table reflection

def get_db(engine):
    """
        Retry a function multiple times if OperationalError occurs.
    """

    session = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = session()
    try:
        yield db
    finally:
        db.close()

@contextmanager
def get_db_session(engine):
    db_session = next(get_db(engine))
    try:
        yield db_session
    finally:
        db_session.close()


def run_with_retry(func, retries=3, delay=0.2):
    for attempt in range(retries):
        try:
            return func()
        except OperationalError as e:
            if attempt < retries - 1:
                time.sleep(delay)
            else:
                raise e


def upsert_table(session, table_name: str, data: dict, schema: str = 'public'):
    """
    Dynamically insert or partially update a PostgreSQL table based on a JSON/dict input.

    Args:
        :param session: SQLAlchemy session (must be provided)
        :param table_name : Name of the table
        :param data : Dictionary containing fields and values
        :param schema: schema of the table
    """

    # Reflect the table structure from the database
    table = Table(table_name, metadata, schema=schema, autoload_with=session.bind)

    # Detect if coordinate value is WKT format 'POINT(...)'
    for field, value in data.items():
        if isinstance(value, str) and value.startswith("POINT("):
            table.c[field].type = Geography(geometry_type="POINT", srid=4326)

    # Get primary key columns
    primary_keys = [key.name for key in table.primary_key]
    if not all(pk in data for pk in primary_keys):
        raise ValueError(f"Primary key(s) {primary_keys} must be present in the data for upsert")

    # Prepare insert statement
    stmt = insert(table).values(**data)

    # Prepare partial update dictionary excluding primary keys
    update_dict = {k: v for k, v in data.items() if k not in primary_keys}

    # Upsert: if conflict on primary key, update only the provided fields
    stmt = stmt.on_conflict_do_update(
        index_elements=primary_keys,
        set_=update_dict
    )

    # Execute statement with retry
    run_with_retry(lambda: session.execute(stmt))


def insert_table(session, table_name: str, data: dict, schema: str = 'public'):
    """
    Dynamically insert a row into a PostgreSQL table without ON CONFLICT handling.
    Suitable for insert-only tables (e.g. junction/many-to-many) that have no unique PK constraint.

    Args:
        :param session: SQLAlchemy session (must be provided)
        :param table_name: Name of the table
        :param data: Dictionary containing fields and values
        :param schema: Schema of the table
    """
    # Reflect the table structure from the database
    table = Table(table_name, metadata, schema=schema, autoload_with=session.bind)

    # Detect if coordinate value is WKT format 'POINT(...)'
    for field, value in data.items():
        if isinstance(value, str) and value.startswith("POINT("):
            table.c[field].type = Geography(geometry_type="POINT", srid=4326)

    # Prepare plain insert statement (no conflict resolution)
    stmt = insert(table).values(**data)

    # Execute statement with retry
    run_with_retry(lambda: session.execute(stmt))


class PostgresqlService:
    _instance = {}

    def __new__(cls, *args, **kwargs):
        key = get_md5(f'{kwargs["url"]}')
        if key not in cls._instance:
            cls._instance[key] = create_engine(
                kwargs["url"],
                pool_size=kwargs.get("pool_size", 5),
                max_overflow=kwargs.get("max_overflow", 10),
                pool_timeout=kwargs.get("pool_timeout", 30),
                pool_recycle=kwargs.get("pool_recycle", 1800),
                pool_pre_ping=True
            )

        return cls._instance[key]
