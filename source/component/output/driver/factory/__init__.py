class OutputDriverFactory:

    @staticmethod
    def create_output_driver(*args, **kwargs):
        if kwargs.get('type') == 'elasticsearch':
            return OutputDriverFactory.create_elasticsearch_output_driver(*args, **kwargs)
        if kwargs.get('type') == 'elasticsearch6':
            return OutputDriverFactory.create_elasticsearch6_output_driver(*args, **kwargs)
        elif kwargs.get('type') == 'kafka':
            return OutputDriverFactory.create_kafka_output_driver(*args, **kwargs)
        elif kwargs.get('type') == 'mysql':
            return OutputDriverFactory.create_mysql_output_driver(*args, **kwargs)
        elif kwargs.get('type') == 'postgres':
            return OutputDriverFactory.create_postgres_output_driver(*args, **kwargs)
        elif kwargs.get('type') == 'postgresql':
            return OutputDriverFactory.create_postgresql_output_driver(*args, **kwargs)
        elif kwargs.get('type') == 'beanstalk':
            return OutputDriverFactory.create_beanstalk_output_driver(*args, **kwargs)
        elif kwargs.get('type') == 's3':
            return OutputDriverFactory.create_s3_output_driver(*args, **kwargs)
        elif kwargs.get('type') == 'mongo':
            return OutputDriverFactory.create_mongo_output_driver(*args, **kwargs)
        elif kwargs.get('type') == 'file':
            return OutputDriverFactory.create_file_output_driver(*args, **kwargs)
        elif kwargs.get('type') == 'postgresql_relational':
            return OutputDriverFactory.create_postgresql_relational_output_driver(*args, **kwargs)
        else:
            return OutputDriverFactory.create_default_output_driver()

    @staticmethod
    def create_elasticsearch_output_driver(*args, **kwargs):
        from component.output.driver.elasticsearch import ElasticSearchOutputDriver
        return ElasticSearchOutputDriver(*args, **kwargs)

    @staticmethod
    def create_elasticsearch6_output_driver(*args, **kwargs):
        from component.output.driver.elasticsearch_6 import ElasticSearch6OutputDriver
        return ElasticSearch6OutputDriver(*args, **kwargs)

    @staticmethod
    def create_kafka_output_driver(*args, **kwargs):
        from component.output.driver.kafka import KafkaOutputDriver
        return KafkaOutputDriver(*args, **kwargs)

    @staticmethod
    def create_mysql_output_driver(*args, **kwargs):
        from component.output.driver.mysql import MySqlOutputDriver
        return MySqlOutputDriver(*args, **kwargs)
    
    @staticmethod
    def create_postgres_output_driver(*args, **kwargs):
        from component.output.driver.postgres import PostgreSqlOutputDriver
        return PostgreSqlOutputDriver(*args, **kwargs)

    @staticmethod
    def create_postgresql_output_driver(*args, **kwargs):
        from component.output.driver.postgresql import PostgresqlOutputDriver
        return PostgresqlOutputDriver(*args, **kwargs)
    
    @staticmethod
    def create_beanstalk_output_driver(*args, **kwargs):
        from component.output.driver.beanstalk import BeanstalkOutputDriver
        return BeanstalkOutputDriver(*args, **kwargs)

    @staticmethod
    def create_s3_output_driver(*args, **kwargs):
        from component.output.driver.s3 import S3OutputDriver
        return S3OutputDriver(*args, **kwargs)

    @staticmethod
    def create_mongo_output_driver(*args, **kwargs):
        from component.output.driver.mongo import MongoOutputDriver
        return MongoOutputDriver(*args, **kwargs)

    @staticmethod
    def create_file_output_driver(*args, **kwargs):
        from component.output.driver.file import FileOutputDriver
        return FileOutputDriver(*args, **kwargs)

    @staticmethod
    def create_postgresql_relational_output_driver(*args, **kwargs):
        from component.output.driver.postgresql_relational import PostgresqlRelationalOutputDriver
        return PostgresqlRelationalOutputDriver(*args, **kwargs)

    @staticmethod
    def create_default_output_driver():
        from component.output.driver.std import StdOutputDriver
        return StdOutputDriver()
