from builtins import staticmethod


class InputDriverFactory:

    @staticmethod
    def create_input_driver(*args, **kwargs):
        if kwargs.get('type') == 'beanstalk':
            return InputDriverFactory.create_beanstalk_driver(*args, **kwargs)
        elif kwargs.get('type') == 'kafka':
            return InputDriverFactory.create_kafka_driver(*args, **kwargs)
        elif kwargs.get('type') == 'mysql':
            return InputDriverFactory.create_mysql_driver(*args, **kwargs)
        elif kwargs.get('type') == 'kafka_confluent':
            return InputDriverFactory.create_kafka_confluent_driver(*args, **kwargs)
        elif kwargs.get('type') == 'csv':
            return InputDriverFactory.create_csv_driver(*args, **kwargs)
        elif kwargs.get('type') == 'file':
            return InputDriverFactory.create_file_driver(*args, **kwargs)
        elif kwargs.get('type') == 'elasticsearch':
            return InputDriverFactory.create_elasticsearch_driver(*args, **kwargs)
    @staticmethod
    def create_beanstalk_driver(*args, **kwargs):
        from component.input.driver.beanstalk import BeanstalkInputDriver
        return BeanstalkInputDriver(*args, **kwargs)
    
    @staticmethod
    def create_kafka_driver(*args, **kwargs):
        from component.input.driver.kafka import KafkaInputDriver
        return KafkaInputDriver(*args, **kwargs)
    
    @staticmethod
    def create_mysql_driver(*args, **kwargs):
        from component.input.driver.mysql import MySqlInputDriver
        return MySqlInputDriver(*args, **kwargs)
    
    @staticmethod
    def create_kafka_confluent_driver(*args, **kwargs):
        from component.input.driver.kafka_confluent import KafkaConfluentInputDriver
        return KafkaConfluentInputDriver(*args, **kwargs)

    @staticmethod
    def create_csv_driver(*args, **kwargs):
        from component.input.driver.csv import CSVInputDriver
        return CSVInputDriver(*args, **kwargs)

    @staticmethod
    def create_file_driver(*args, **kwargs):
        from component.input.driver.file import FileInputDriver
        return FileInputDriver(*args, **kwargs)

    @staticmethod
    def create_elasticsearch_driver(*args,**kwargs):
        from component.input.driver.elasticsearch import ElasticsearchInputDriver
        return ElasticsearchInputDriver(*args, **kwargs)