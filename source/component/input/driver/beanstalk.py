import json
from time import sleep

from greenstalk import Client, DEFAULT_PRIORITY, TimedOutError, NotFoundError
from loguru import logger

from component.input.driver import InputDriver


class BeanstalkInputDriver(InputDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert 'host' in kwargs
        assert 'tube' in kwargs or 'tubes' in kwargs
        tubes = [kwargs['tube']] if kwargs.get('tube') else kwargs['tubes']
        self.kick_if_empty = kwargs.get('kick_if_empty', False)
        self.kick_job_count = kwargs.get('kick_job_count', 10)
        if self.kick_if_empty:
            self.use_beanstalk = Client((kwargs.get('host'), kwargs.get('port', 11300)), use=tubes[0])
        self.beanstalk = Client((kwargs.get('host'), kwargs.get('port', 11300)), watch=tubes)
        self.job = None

    def __delete(self):
        if self.job:
            self.beanstalk.delete(self.job)
            self.job = None

    def __bury(self):
        if self.job:
            self.beanstalk.bury(self.job)

    def __release(self, **kwargs):
        if self.job:
            self.beanstalk.release(self.job, priority=kwargs.get('priority', DEFAULT_PRIORITY),
                                   delay=kwargs.get('delay', 30))

    def __iter__(self):
        while True:
            try:
                self.job = self.beanstalk.reserve(timeout=10)
                yield json.loads(self.job.body)
            except TimedOutError:
                if self.kick_if_empty:
                    self.use_beanstalk.kick(self.kick_job_count)
                logger.info('no job available')
                sleep(10)
            except TimeoutError:
                self.__release()
            except BrokenPipeError as e:
                raise e
            except Exception as e:
                self.__bury()
                logger.error(str(e))
            except NotFoundError as e:
                logger.warning(str(e))

    def exception_handler(self, **kwargs):
        if kwargs.get('action') == 'release':
            self.__release()
        elif kwargs.get('action') in ['delete', 'success']:
            self.__delete()
        else:
            self.__bury()

    def close(self):
        pass
