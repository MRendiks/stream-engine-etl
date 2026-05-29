import hashlib
import json
from hashlib import md5

import re
import datetime
from zoneinfo import ZoneInfo

import dateparser
import jmespath
import pytz
from jmespath import functions
import requests


def get_md5(string: str) -> str:
    return hashlib.md5(string.encode("utf-8")).hexdigest()


def mapping_builder(mapping, initial_pattern=None):
    if isinstance(mapping, dict) or isinstance(mapping, list):
        if initial_pattern:
            mapping = json.dumps(mapping)
            mapping = '.'.join([initial_pattern if initial_pattern else '', mapping]).replace('"', "")
        else:
            mapping = json.dumps(mapping).replace('"', "")

    return mapping.replace("`", '"')

def is_filtered(filters, data, jmespath_options=None):
    filtered = False

    if filters:
        if not isinstance(filters, list):
            filters = [filters]

        for _filter in filters:
            if isinstance(_filter, dict):
                values = jmespath.search(_filter["field"], data, options=jmespath_options) or []
                if not isinstance(values, list):
                    values = [values]

                if not bool(list(set(values) & set(_filter["values"]))):
                    return True
            else:
                field_filter, value_filter = _filter.split(":")
                data_value = jmespath.search(field_filter, data, options=jmespath_options)
                if value_filter == "is_exists":
                    if not data_value:
                        filtered = True
                elif data_value != value_filter:
                    filtered = True

    return filtered

def get_custom_function(**kwargs):
    if kwargs.get("load_custom_functions"):
        return jmespath.Options(custom_functions=CustomFunction())
    return None


def convert_date_to_timezone(src_dt, src_tz, dest_tz):
    naive_dt = dateparser.parse(src_dt)
    src_aware_dt = naive_dt.replace(tzinfo=ZoneInfo(src_tz))
    dst_aware_dt = src_aware_dt.astimezone(tz=ZoneInfo(dest_tz))

    return dst_aware_dt


class CustomFunction(functions.Functions):
    @functions.signature({'types': ['string', 'array', 'null']})
    def _func_lower(self, args):
        if args:
            if isinstance(args, str):
                return args.lower()
            return [arg.lower() for arg in args]
        return

    @functions.signature({'types': ['string', 'null']})
    def _func_to_date(self, args):
        if args:
            res = dateparser.parse(args)
            return res
        return

    @functions.signature({'types': ['string', 'number', 'null']})
    def _func_to_int(self, arg):
        if arg:
            return int(arg)

        return 0

    @functions.signature({'types': ['string', 'number', 'null']})
    def _func_to_nil(self, arg):
        if not arg:
            return 0

    @functions.signature({'types': ['string', 'number', 'null']}, {'types': ['string', 'null']})
    def _func_to_date_format(self, args, format_: str = "%Y-%m-%d %H:%M:%S"):
        if args:
            try:
                if isinstance(args, (int, float)):
                    from datetime import datetime
                    res = datetime.fromtimestamp(args)
                else:
                    res = dateparser.parse(str(args))

                if res and format_:
                    return res.strftime(format_)
                else:
                    return res
            except (ValueError, TypeError, OSError):
                return None
        return None

    @functions.signature({'types': ['string']})
    def _func_to_utc(self, date_str):
        local_dt = dateparser.parse(date_str)
        utc_dt = local_dt.astimezone(pytz.UTC)
        return utc_dt

    @functions.signature({'types': ['array', 'null']})
    def _func_to_point_pg(self, args):
        if args and isinstance(args, list):
            return f'POINT({args[0]} {args[1]})'
        return

    @functions.signature({'types': ['object']}, {'types': ['string']})
    def _func_flatten_field(self, obj, field_name):
        nested = obj.get(field_name, {})
        if not isinstance(nested, dict):
            return {}
        return {f"{field_name}_{k}": v for k, v in nested.items()}

    @functions.signature({'types': ['array', 'object', 'null']})
    def _func_json_dumps(self, args):
        return json.dumps(args, default=str)

    @functions.signature({'types': ['string', 'array', 'object', 'null']})
    def _func_json_loads(self, arg):
        """
        Parse string JSON menjadi object/array Python.

        Berguna ketika field yang seharusnya list/object ternyata datang sebagai
        string JSON-encoded dari source (e.g. LLM output yang di-serialize).

        Contoh:
            Source  : "[\"item1\", \"item2\"]"  ← string, bukan array
            Result  : ["item1", "item2"]         ← array Python

        Usage di config:
            "preventive_measure": "json_loads(raw_analysis_result.analysis_result.preventive_measure)"
        """
        if arg is None:
            return None
        if not isinstance(arg, str):
            # Sudah berbentuk object/array, kembalikan apa adanya
            return arg
        try:
            return json.loads(arg)
        except (json.JSONDecodeError, ValueError):
            # Bukan JSON valid — kembalikan sebagai list satu item (graceful fallback)
            return [arg] if arg.strip() else None

    @functions.signature({'types': ['string', 'array', 'null']})
    def _func_ensure_list(self, arg):
        """
        Pastikan nilai selalu berupa list, apapun bentuk input-nya.

        Kasus yang ditangani:
            null                → []
            "string biasa"      → ["string biasa"]
            "[\"a\", \"b\"]"   → ["a", "b"]   (string JSON → di-parse dulu)
            ["a", "b"]          → ["a", "b"]   (sudah list, dikembalikan langsung)

        Berguna untuk field yang kadang list, kadang string, kadang null:
            "target_stakeholder": "ensure_list(raw_analysis_result.analysis_result.target_stakeholder)"
        """
        if arg is None:
            return []
        if isinstance(arg, list):
            return arg
        if isinstance(arg, str):
            stripped = arg.strip()
            if not stripped:
                return []
            # Coba parse sebagai JSON array
            if stripped.startswith('['):
                try:
                    parsed = json.loads(stripped)
                    return parsed if isinstance(parsed, list) else [parsed]
                except (json.JSONDecodeError, ValueError):
                    pass
            # Bukan JSON array → wrap sebagai single-item list
            return [stripped]
        return [arg]

    @functions.signature({'types': ['string', 'array', 'null']})
    def _func_upper(self, args):
        if args:
            if isinstance(args, str):
                return args.upper()
            return [arg.upper() for arg in args]
        return

    @functions.signature({'types': ['string', 'array', 'null']})
    def _func_title(self, args):
        if args:
            if isinstance(args, str):
                return args.title()
            return [arg.title() for arg in args]
        return

    @functions.signature({'types': ['array']}, {'types': ['object']})
    def _func_dict_duplicate(self, data, data_duplicate):
        if data:
            for datum in data:
                datum.update(data_duplicate)

            return data
        return

    @functions.signature({'types': ['string', 'null']})
    def _func_md5(self, arg):
        if arg:
            return get_md5(arg)
        return

    """
       Args:
           index 0 : text_1, fist text to combine
           index 1 : text_2, second text to combine
           index 2 : splitter between text_1 and text_2, default "" (empty string)
       """

    @functions.signature({'types': ['string', 'null'], 'variadic': True})
    def _func_combine_text(self, *args):
        splitter = ""
        if len(args) > 2:
            splitter = args[2]
        return f"{args[0]}{splitter}{args[1]}"

    @functions.signature({'types': ['string', 'null']}, {'types': ['string']}, {'types': ['string']})
    def _func_replace(self, arg: str, old, new):
        if arg:
            return arg.replace(old, new)
        return

    @functions.signature({'types': ['boolean', 'array', 'object', 'null', 'string', 'number']},
                         {'types': ['string']},
                         {'types': ['boolean', 'array', 'object', 'null', 'string', 'number']},
                         {'types': ['boolean', 'array', 'object', 'null', 'string', 'number']},
                         {'types': ['boolean', 'array', 'object', 'null', 'string', 'number']})
    def _func_conditions(self, value, operation, value_operation, true_condition, false_condition):
        if operation.lower() in ["is", "==", "="] and value == value_operation:
            return true_condition
        elif operation.lower() in ["is not", "is_not", "not", "!=", "<>"] and value != value_operation:
            return true_condition
        elif operation.lower() == "in" and value in value_operation:
            return true_condition
        elif operation.lower() in ["gt", "greater than", ">"] and value > value_operation:
            return true_condition
        elif operation.lower() in ["lt", "lower than", "<"] and value < value_operation:
            return true_condition
        elif operation.lower() in ["gte", "greater than equal", ">="] and value >= value_operation:
            return true_condition
        elif operation.lower() in ["lt", "lower than equal", "<="] and value <= value_operation:
            return true_condition

        return false_condition

    @functions.signature({'types': ['array', 'string', 'null', 'number' ]},
                         {'types': ['array', 'string', 'null', 'number']})
    def _func_concat(self, data, additional_data) -> list:
        if data is None:
            data = []
        elif not isinstance(data, list):
            data = [data]

        if additional_data is None:
            additional_data = []
        elif not isinstance(additional_data, list):
            additional_data = [additional_data]

        data += additional_data

        return data

    @functions.signature({'types': ['boolean', 'array', 'null', 'string', 'number', 'expref', 'object']},
                         {'types': ['string', 'null']})
    def _func_default(self, data, default):
        if not data:
            try:
                return json.loads(default)
            except (Exception,):
                return default
        else:
            return data

    @functions.signature({'types': ['array', 'object', 'null']},
                         {'types': ['object']})
    def _func_update_dict(self, data, additional_data) -> list:
        if data:
            if isinstance(data, dict):
                data = [data]

            for datum in data:
                datum.update(additional_data)

        return data
    @functions.signature({'types': ['string']}, {'types': ['string']}, {'types': ['string']}, {'types': ['string']})
    def _func_media_path(self, platform, created_at, _id, type_):
        date_ = dateparser.parse(created_at).strftime("%Y%m%d")
        ext = "jpg" if type_ == "image" else "mp4"
        dir_ = md5(_id.encode('utf-8')).hexdigest()
        path = f"/image-admiralty/media/{platform}/{date_}/{dir_[-4:-2]}/{dir_[-2:]}/{_id}/{_id}.{ext}"

        return path

    @functions.signature({'types': ['string', 'number', 'null']}, {'types': ['string', 'null']})
    def _func_str_to_date_format(self, date_input, format_: str = "%Y-%m-%dT%H:%M:%SZ"):
        if not date_input:
            return None
        else:
            try:
                date_str = str(date_input)
                dt = datetime.datetime.strptime(date_str, "%a %b %d %H:%M:%S %z %Y")
            except (Exception,):
                dt = dateparser.parse(str(date_input))

        if dt and format_:
            return dt.strftime(format_)
        return dt

    @functions.signature({'types': ['string', 'null']})
    def _func_remove_word_in_int(self, arg: str):
        if not arg:
            return None
        pattern = r'([\d,\.]+)\s*([KMB]?)'
        clean_arg = re.sub(r'\b(subscribers?|videos?|views?|likes?|followers?|following)\b', '', arg, flags=re.IGNORECASE)
        match = re.search(pattern, clean_arg, re.IGNORECASE)
        if match:
            number_str = match.group(1).replace(',', '')
            multiplier = match.group(2).upper()
            try:
                number = float(number_str)
                if multiplier == 'K':
                    number *= 1000
                elif multiplier == 'M':
                    number *= 1000000
                elif multiplier == 'B':
                    number *= 1000000000
                return int(number)

            except ValueError:
                return None

        return None

    @functions.signature({'types': ['string', 'null']}, {'types': ['number','string','null']})
    def _func_build_twitter_url(self, username: str, user_id: int):
        if username and user_id:
            return f"https://twitter.com/{username}/status/{user_id}"
        return
    
    @functions.signature({'types': ['string','null']})
    def _func_build_youtube_url(self, video_id: str):
        if video_id:
            return f"https://www.youtube.com/watch?v={video_id}"
        return None

    @functions.signature({'types': ['string', 'null']})
    def _func_extract_subtitle(self, video_subtitles_url: str):
        path = 'subtitle.srt'
        if video_subtitles_url:
            response = requests.get(video_subtitles_url)
            if response.status_code == 200:
                with open(path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                print("Subtitle downloaded successfully.")
            with open(path, 'r', encoding='utf-8') as file:
                subtitle_text = file.read()
                return subtitle_text

        return None

    @functions.signature({'types': ['array','string', 'null']})
    def _func_get_hashtags(self, data):
        if not data:
            return []

        if isinstance(data, list):
            hashtags = []
            for item in data:
                if isinstance(item, dict) and 'text' in item:
                    hashtags.append(item['text'])
                elif isinstance(item, str):
                    hashtags.append(item)
            return hashtags

        elif isinstance(data, str):
            hashtags = re.findall(r"#(\w+)", data)
            return hashtags

        return []

    @functions.signature({'types': ['string', 'number', 'null']}, {'types': ['string', 'null']}, {'types': ['string', 'number']})
    def _func_split_index(self, text: str, sep, index):
        if not text:
            return text

        if not sep:
            sep = "-"

        return str(text).split(sep)[int(index)]
