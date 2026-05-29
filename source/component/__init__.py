import traceback

from loguru import logger

from component.filter import Filter
from component.input import Input
from component.output import Output
from component.process import Process


class JobStatus:
    IN_PROGRESS = 'in_progress'
    ERROR = 'error'
    SUCCESS = 'success'


class Wrapper:
    def __init__(self, **configs):
        self.input_ = Input(**configs.get('input'))
        self.processes = self.init_process_driver(configs.get('process'))
        self.outputs = self.init_output_drivers(configs.get('output'))
        self.filters = self.init_filter_driver(configs.get("filter", []))
        self.sentry = configs.get("sentry")

    @staticmethod
    def init_output_drivers(output_configs):
        output_drivers = list()
        for config in output_configs:
            output_drivers.append(Output(**config))

        return output_drivers

    @staticmethod
    def init_process_driver(process_configs):
        process_drivers = list()
        for config in process_configs:
            process_drivers.append(Process(**config))

        return process_drivers

    @staticmethod
    def init_filter_driver(filter_configs):
        filter_drivers = list()
        for config in filter_configs:
            filter_drivers.append(Filter(**config))

        return filter_drivers

    def capture_log(self, **kwargs):
        pass

    @staticmethod
    def ensure_list(x):
        return x if isinstance(x, list) else [x]

    def run(self):
        logger.info("Start worker")

        status = JobStatus.IN_PROGRESS

        try:
            for datum in self.input_:
                try:
                    if not isinstance(datum, list):
                        datum = [datum]
                    for filter_driver in self.filters:
                        if datum:
                            datum = [item for d in datum if d is not None for item in self.ensure_list(filter_driver.filter(d))]

                    for process_driver in self.processes:
                        if datum:
                            datum = [item for d in datum if d is not None for item in self.ensure_list(process_driver.process(d))]

                    if datum:
                        for output_driver in self.outputs:
                            for d in datum:
                                output_driver.put(d)

                    self.input_.exception_handler(action='success')
                    status = JobStatus.SUCCESS
                except KeyboardInterrupt:
                    raise
                except BrokenPipeError:
                    raise
                except Exception as e:
                    self.error_handling(e)
                    if str(e) == "QueueFull":
                        self.input_.exception_handler(action='waiting')
                        status = JobStatus.WAITING
                        logger.info("In waiting state. Skipping processing.")
                    status = JobStatus.ERROR
                    self.input_.exception_handler()
                finally:
                    self.capture_log(status=status)
        except KeyboardInterrupt:
            logger.info("Shutting down")
        except Exception as e:
            self.error_handling(e)
        finally:
            for output_driver in self.outputs:
                output_driver.before_exit()
                logger.info(f"Output {output_driver.driver.__class__} run before exit")

            self.input_.close()

    def error_handling(self, e: Exception):
        print(traceback.format_exc())
        logger.error(e)
