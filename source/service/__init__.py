from service.elasticsearch import ElasticSearchService

from service.kafka import KafkaProducerService
from service.llm import LLMAPIService
# from service.sentry import SentryService
from service.mysql import MySQLService
from service.postgres import PostgreSQLService
from service.postgresql import PostgresqlService
from service.redis import RedisService
from service.ssdb import SSDBService
from service.http_request import HTTPRequestService


class Service:

    @staticmethod
    def elasticsearch(*args, **kwargs):
        return ElasticSearchService(*args, **kwargs)

    @staticmethod
    def kafka_producer(*args, **kwargs):
        return KafkaProducerService(*args, **kwargs)
    
    @staticmethod
    def mysql_service(*args, **kwargs):
        return MySQLService(*args, **kwargs)
    
    @staticmethod
    def postgres_service(*args, **kwargs):
        return PostgreSQLService(*args, **kwargs)

    @staticmethod
    def postgresql_service(*args, **kwargs):
        return PostgresqlService(*args, **kwargs)
    @staticmethod
    def llm_api(*args, **kwargs):
        return LLMAPIService(*args, **kwargs)

    @staticmethod
    def ssdb(*args, **kwargs):
        return SSDBService(*args, **kwargs)

    @staticmethod
    def hit_api_post():
        return HTTPRequestService()

    @staticmethod
    def redis(*args, **kwargs):
        return RedisService(*args, **kwargs)
