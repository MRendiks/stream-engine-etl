from pydantic.v1 import BaseSettings, Field
from typing import Optional


class BaseSetting(BaseSettings):
    MONGO_URI: Optional[str] = Field(default=None)
    MONGO_HOST: str
    MONGO_USER: str
    MONGO_PASS: str
    MONGO_DB: str
    MONGO_PORT: int
    MONGO_COLLECTION: str

    class Config:
        env_file = ".env"


settings = BaseSetting()
