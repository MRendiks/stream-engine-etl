from time import sleep

from elasticsearch7 import Elasticsearch, ElasticsearchException
from loguru import logger

from component.input.driver import InputDriver


class ElasticsearchInputDriver(InputDriver):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert 'host' in kwargs
        assert 'index' in kwargs
        self.host = kwargs.get('host')
        self.port = kwargs.get('port', 5200)
        self.username = kwargs.get('username')
        self.password = kwargs.get('password')
        self.index = kwargs.get('index')
        self.scroll = kwargs.get('scroll', '10m')
        self.batch_size = kwargs.get('batch_size', 500)
        self.body = kwargs.get('body', {})
        self.scroll_id = None
        self.is_batch = kwargs.get("is_batch", False)
        self.max_retries = kwargs.get("max_retries", 3)
        self.retry_delay = kwargs.get("retry_delay", 5)
        
        self.__init_elasticsearch()
        
    def __init_elasticsearch(self):
        es_config = {
            'timeout': 600,
            'max_retries': 3,
            'retry_on_timeout': True,
            'verify_certs': False,
            'ssl_show_warn': False
        }
        if self.username and self.password:
            es_config['http_auth'] = (self.username, self.password)
        if self.host.startswith('http://') or self.host.startswith('https://'):
            hosts = [f"{self.host}:{self.port}"]
        else:
            protocol = 'http'
            hosts = [f"{protocol}://{self.host}:{self.port}"]
        logger.info(f"Connecting to Elasticsearch: {hosts}")
        try:
            self.es = Elasticsearch(hosts, **es_config)
        except Exception as e:
            logger.error(f"Failed to connect to Elasticsearch: {e}")
            raise

    def __iter__(self):
        retry_count = 0
        while retry_count < self.max_retries:
            try:
                logger.info(f"Start Process Elastic (Attempt {retry_count + 1}/{self.max_retries})")
                
                response = self.es.search(
                    index=self.index, 
                    body=self.body, 
                    size=self.batch_size, 
                    scroll=self.scroll,
                    request_timeout=600
                )
                
                self.scroll_id = response.get('_scroll_id')
                total_hits = response['hits']['total']['value'] if isinstance(response['hits']['total'], dict) else response['hits']['total']
                logger.info(f"Starting scroll search on {self.index}, total hits: {total_hits}")
                
                hits = response['hits']['hits']
                processed_data = 0
                
                for hit in hits:
                    yield hit['_source']
                    processed_data += 1
                
                while hits and self.scroll_id and not self.is_batch:
                    try:
                        response = self.es.scroll(
                            scroll_id=self.scroll_id, 
                            scroll=self.scroll,
                            request_timeout=600
                        )
                        hits = response['hits']['hits']
                        
                        for hit in hits:
                            yield hit['_source']
                            processed_data += 1

                        if not hits:
                            logger.info(f"Scroll completed. Processed {processed_data} documents from {self.index}")
                            break
                            
                    except ElasticsearchException as e:
                        if '504' in str(e) or 'timeout' in str(e).lower():
                            logger.warning(f"Scroll timeout, retrying... ({retry_count + 1}/{self.max_retries})")
                            sleep(self.retry_delay)
                            retry_count += 1
                            break
                        else:
                            logger.error(f"Error during scroll operation: {str(e)}")
                            self.exception_handler(action='error', error=e)
                            break                
                break
                    
            except ElasticsearchException as e:
                if '504' in str(e) or 'timeout' in str(e).lower():
                    logger.warning(f"Initial search timeout, retrying... ({retry_count + 1}/{self.max_retries})")
                    sleep(self.retry_delay)
                    retry_count += 1
                    if retry_count >= self.max_retries:
                        logger.error("Max retries reached, giving up")
                        self.exception_handler(action='error', error=e)
                        break
                else:
                    self.exception_handler(action='error', error=e)
                    break
            finally:
                self._clear_scroll()
            
    def _clear_scroll(self):
        if self.scroll_id:
            try:
                self.es.clear_scroll(scroll_id=self.scroll_id)
                logger.info("Cleared scroll context")
            except ElasticsearchException as e:
                logger.error(f"Error clearing scroll: {str(e)}")
            finally:
                self.scroll_id = None

    def exception_handler(self, **kwargs):
        action = kwargs.get('action')
        if action == 'error':
            error = kwargs.get('error')
            logger.error(f"Error encountered: {str(error)}")
            self._clear_scroll()
        elif action == 'success':
            logger.success("Success Getting Data")
        else:
            logger.warning(f"Unhandled action in exception handler: {action}")

    def close(self):
        self._clear_scroll()
        logger.info("Elasticsearch input driver closed")