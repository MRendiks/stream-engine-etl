from builtins import staticmethod


class ProcessDriverFactory:

    @staticmethod
    def create_process_driver(*args, **kwargs):
        if kwargs.get('type') == 'mapping':
            return ProcessDriverFactory.create_mapping_process(*args, **kwargs)
        elif kwargs.get('type') == 'mapping_general':
            return ProcessDriverFactory.create_mapping_general_process(*args, **kwargs)
        elif kwargs.get("type") == "additional_info":
            return ProcessDriverFactory.create_additional_info_process(*args, **kwargs)
        elif kwargs.get("type") == "remove_data":
            return ProcessDriverFactory.create_remove_data_process(*args, **kwargs)
        elif kwargs.get("type") == "http_request_general":
            return ProcessDriverFactory.create_http_request_general_process(*args, **kwargs)
        elif kwargs.get("type") == "elasticsearch":
            return ProcessDriverFactory.create_elasticsearch_process(*args, **kwargs)
   

    @staticmethod
    def create_mapping_process(*args, **kwargs):
        from component.process.driver.mapping import MappingProcessDriver
        return MappingProcessDriver(*args, **kwargs)

    @staticmethod
    def create_mapping_general_process(*args, **kwargs):
        from component.process.driver.mapping import MappingGeneralProcessDDriver
        return MappingGeneralProcessDDriver(*args, **kwargs)

    @staticmethod
    def create_additional_info_process(*args, **kwargs):
        from component.process.driver.general_process import AdditionalInfoGenerator
        return AdditionalInfoGenerator(*args, **kwargs)

    @staticmethod
    def create_remove_data_process(*args, **kwargs):
        from component.process.driver.general_process import RemoveDataDriver
        return RemoveDataDriver(*args, **kwargs)

    @staticmethod
    def create_http_request_general_process(*args, **kwargs):
        from component.process.driver.general_process import HTTPRequestGeneralDriver
        return HTTPRequestGeneralDriver(*args, **kwargs)

    @staticmethod
    def create_elasticsearch_process(*args, **kwargs):
        from component.process.driver.elasticsearch import ElasticsearchProcessDDriver