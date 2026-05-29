import copy
from typing import Any
from datetime import datetime

import dateparser
import jmespath
from elasticsearch7 import NotFoundError, helpers, Elasticsearch
from loguru import logger

from component.output.driver import OutputDriver


class ElasticSearchOutputDriver(OutputDriver):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "hosts" in kwargs, "hosts must be provided"
        assert "username" in kwargs, "username must be provided"
        assert "password" in kwargs, "password must be provided"
        self.suffix = kwargs.get('suffix')
        self.format = kwargs.get('format')
        self.bulk = kwargs.get('bulk', 100)
        self.index = kwargs.get('index')
        self.es = Elasticsearch(
            hosts=[kwargs.get('hosts')],
            http_auth=(kwargs.get('username'), kwargs.get('password')),
            verify_certs=False,
        )
        self.script = kwargs.get('script')
        self.script_params_field = kwargs.get('script_params_field')
        self.actions = []
        self.source = kwargs.get('source')
        self.op_type = kwargs.get('op_type', 'update')
        self.is_upsert = kwargs.get('is_upsert', True)

        assert self.op_type in ["index", "create", "update"], '_op_type must be one of "index", "create", "update"'

    def evaluate_condition(self, year, condition):
        try:
            expression = condition.replace('year', str(year))
            if '>=' in expression:
                threshold = int(expression.split('>=')[1].strip())
                return year >= threshold
            elif '==' in expression:
                threshold = int(expression.split('==')[1].strip())
                return year == threshold
            elif '<' in expression:
                threshold = int(expression.split('<')[1].strip())
                return year < threshold
            else:
                return False
        except Exception as e:
            logger.warning(f"Could not evaluate condition '{condition}': {e}")
            return False

    def get_dynamic_format(self, date_value):
        if not self.format:
            return "%Y"
        
        if isinstance(date_value, str):
            parsed_date = dateparser.parse(date_value)
        elif isinstance(date_value, datetime):
            parsed_date = date_value
        else:
            return self.format.get("default_format", "%Y")
        
        if not parsed_date:
            return self.format.get("default_format", "%Y")
        
        year = parsed_date.year
        
        conditions = self.format.get("conditions", [])
        if conditions:
            for condition in conditions:
                if condition.get("year") == year:
                    return condition.get("format_date", "%Y")
        
        rules = self.format.get("rules", [])
        if rules:
            for rule in rules:
                condition = rule.get("condition")
                if self.evaluate_condition(year, condition):
                    return rule.get("format_date", "%Y")
        
        return self.format.get("format_date", self.format.get("default_format", "%Y"))

    def put(self, data: Any):
        data = {k: v for k, v in data.items() if k != ''}
        index = copy.deepcopy(self.index)

        if self.suffix:
            suffix_value = jmespath.search(self.suffix, data)
            if suffix_value is None:
                logger.error(f"Suffix value is missing for document {data['id']}")
                return
            try:
                if self.format:
                    format_ = jmespath.search('type', self.format)
                    if format_ == 'date':
                        date_format = self.get_dynamic_format(suffix_value)
                        parsed_date = dateparser.parse(suffix_value)
                        if parsed_date:
                            suffix_date = f"{parsed_date.strftime(date_format)}"
                            index = f"{self.index}-{suffix_date}"
                            logger.debug(f"Generated index: {index} using format: {date_format} for year: {parsed_date.year}")
                    else:
                        index = f"{self.index}-{suffix_value}"
                else:
                    index = f"{self.index}-{suffix_value}"

            except Exception as e:
                logger.error(f"Invalid date format in suffix for document {data.get('id', 'unknown')}: {e}")
                return
        logger.info(f'insert data with id {data["id"]} to index {index}')
        action = {
            "_op_type": self.op_type,
            "_index": index,
            "_id": data['id'],
            "_source": data
        }
        if self.is_upsert:
            action = {
                "_op_type": self.op_type,
                "_index": index,
                "_id": data['id'],
                "doc": data,
                "doc_as_upsert": True
            }

        if self.script:
            del action['doc']
            del action['doc_as_upsert']
            if self.script_params_field:
                self.script['params'] = {
                    self.script_params_field: jmespath.search(self.script_params_field, data)
                }
            action.update({
                "script": self.script,
                "upsert": data
            })

        self.actions.append(action)

        if len(self.actions) >= self.bulk:
            self._process_bulk_actions()

    def _process_bulk_actions(self):
        try:
            helpers.bulk(self.es, self.actions)
            for act in self.actions:
                logger.info(f"Successfully indexed doc with id {act['_id']} into index {act['_index']}")
        except Exception as e:
            logger.error(f"An error occurred during bulk indexing: {e}")
        finally:
            self.actions.clear()

    def check_duplicate_document(self, doc_id):
        index = self.index
        try:
            document = self.es.get(index=index, id=doc_id)
            logger.debug(document)
            return True
        except NotFoundError:
            return False

    def before_exit(self):
        self._process_bulk_actions()