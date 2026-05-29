import json
from typing import Any

from component.output.driver import OutputDriver


class StdOutputDriver(OutputDriver):

    def put(self, data: Any):
        print(json.dumps(data, default=str))

    def before_exit(self):
        pass
