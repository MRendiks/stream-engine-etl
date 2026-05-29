from datetime import datetime
from time import time
import pandas as pd
import dateparser
import jmespath
import hashlib


OPERATOR_MAPPING = {
    '+': lambda a, b: a + b,
    '-': lambda a, b: a - b,
    '/': lambda a, b: a / b,
    '*': lambda a, b: a * b
}


def get_value(data, detail_config):
    if detail_config.get("value"):
        return detail_config.get("value")
    else:
        result = data

        sources = detail_config["source"]
        if "," in sources:
            temp = []
            for source in sources.split(","):
                temp.append(get_value_by_source(source, result, data, detail_config))
            result = temp
        else:
            result = get_value_by_source(sources, result, data, detail_config)
        return result


def get_value_by_source(source, temp, data, detail_config):
    temp = jmespath.search(source, data)
    if "default" in detail_config:
        if detail_config["default"] == "now()":
            temp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        elif detail_config["default"] == "time()":
            temp = time()
        else:
            temp = detail_config["default"]

    if "index" in detail_config:
        temp = temp[detail_config["index"]]

    if "format" in detail_config and detail_config["format"] and temp is not None:

        for _format in detail_config["format"]:
            if "source" in _format or "value" in _format:
                _format_value = get_value(data, {"source": _format["source"], "type": "int"}) if "source" in _format else _format["value"]
            else:
                _format_value = None

            if type(temp) == list and "as_single_value" not in detail_config:
                temp_list = []
                for tem in temp:
                    temp_list.append(format_data(_format, tem, _format_value))
                temp = temp_list
            else:
                temp = format_data(_format, temp, _format_value)
    
    if "filter" in detail_config and isinstance(temp, list):
        filtered_result = []
        for item in temp:
            filter_key = item.get(detail_config['filter'].get('filter_key'))
            key = filter_key.lower() if isinstance(filter_key, str) else filter_key
            if detail_config['filter'].get('filter_value'):
                if isinstance(item, dict) and detail_config['filter']['filter_value'] in key:
                    filtered_result.append(item)
                elif isinstance(item, str) and detail_config['filter']['filter_value'] in item:
                    filtered_result.append(item)
                    
            elif detail_config['filter'].get('filter_source'):
                value = get_value(data, {'source': detail_config['filter']['filter_source']})
                if isinstance(item, dict) and value in key:
                    filtered_result.append(item)
                elif isinstance(item, str) and value in item:
                    filtered_result.append(item)

        temp = filtered_result
        
    if "type" in detail_config and temp is None:
        if detail_config["type"] in ["int", "float"]:
            temp = 0
        elif detail_config["type"] == "string":
            temp = None
        elif "list" in detail_config["type"]:
            temp = []
            
    return temp


def format_data(_format, temp, _format_value):
    if _format["type"] == "text format":
        if _format["value"] == "lower case":
            temp = temp.lower()
        elif _format["value"] == "upper case":
            temp = temp.upper()
        elif _format["value"] == "title case":
            temp = temp.title()
    elif _format["type"] in ["+", "-", "/", "*"]:
        temp = OPERATOR_MAPPING[_format["type"]](temp, int(_format_value))
    elif _format["type"] == "encode":
        if _format["value"] == "md5":
            temp = hashlib.md5(temp.encode()).hexdigest()
    elif _format["type"] == "add text":
        if _format["position"] == "end":
            temp = f"{temp}{_format_value}"
        else:
            temp = f"{_format_value}{temp}"
    elif _format["type"] == "parse type":
        if _format["to"] == "int":
            temp = int(temp)
        elif _format["to"] == "date":
            temp = dateparser.parse(temp)
        elif _format["to"] == "date string":
            temp = dateparser.parse(temp)
            if _format.get("format"):
                temp = temp.strftime(_format["format"])
            else:
                temp = temp.strftime("%Y-%m-%d %H:%M:%S")
        elif _format["to"] == "string":
            if _format["from"] == "date":
                temp = temp.strftime(_format["format"])
            elif _format["from"] == "list":
                temp = _format["separator"].join(temp)
            else:
                temp = str(temp)
        elif _format["to"] == "list":
            temp = [t.strip() for t in temp.split(_format["separator"])]

    return temp


def get_response_result(response, response_config):
    result = None
    for res_config in response_config["result_value"]:
        if res_config["type"] == "get_value":
            result = get_value(response, {"source": res_config["source"]})
        elif res_config["type"] in ["+", "-", "/", "*"]:
            result = OPERATOR_MAPPING[res_config["type"]](result, response[res_config["source"]])

    if "ignore_value" in response_config:
        result = [x for x in result if x not in response_config["ignore_value"]]
    return result


def mapper_raw(data, map_config):
    result = {}
    for field_name, detail_config in map_config.items():
        if "mapper_type" in detail_config:
            if detail_config["mapper_type"] == "dict":
                temp = {}
                for sub_field_name, sub_detail_config in detail_config["detail_fields"].items():
                    temp[sub_field_name] = get_value(data, sub_detail_config)
                result[field_name] = temp
            elif detail_config["mapper_type"] == "list of dict":
                temp = []
                values = get_value(data, detail_config)
                if values:
                    for value in values:
                        sub_temp = {}
                        for sub_field_name, sub_detail_config in detail_config["detail_fields"].items():
                            sub_temp[sub_field_name] = get_value(value, sub_detail_config)
                        temp.append(sub_temp)
                result[field_name] = temp
        else:
            if detail_config['source'] == 'default':
                result[field_name] = data
            else:
                value = get_value(data, detail_config)
                result[field_name] = value
    return result
