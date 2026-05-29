from abc import ABC, abstractmethod
from typing import Any

import jmespath


class ProcessDriver(ABC):

    def __init__(self, *args, **kwargs):
        pass

    @abstractmethod
    def process(self, data: Any):
        return data

    # Fungsi rekursif untuk membuang nilai None beserta kuncinya dari dictionary atau list
    def remove_nulls(self, data):
        if isinstance(data, dict):  # Jika data adalah dictionary
            clean_dict = {}
            for key, value in data.items():
                if value is None:
                    continue  # Buang kunci dengan nilai None
                elif isinstance(value, (dict, list)):  # Jika value adalah dict atau list, lakukan rekursi
                    nested_clean = self.remove_nulls(value)
                    if nested_clean:  # Tambahkan hanya jika tidak kosong
                        clean_dict[key] = nested_clean
                else:
                    clean_dict[key] = value
            return clean_dict
        elif isinstance(data, list):  # Jika data adalah list
            clean_list = []
            for item in data:
                if item is None:
                    continue  # Buang elemen dengan nilai None
                elif isinstance(item, (dict, list)):  # Jika item adalah dict atau list, lakukan rekursi
                    nested_clean = self.remove_nulls(item)
                    if nested_clean:  # Tambahkan hanya jika tidak kosong
                        clean_list.append(nested_clean)
                else:
                    clean_list.append(item)
            return clean_list
        return data  # Jika bukan dict atau list, kembalikan data apa adanya

    def map_nominatim_es(self, location):
        pattern = """
        {
            "city_coordinate": {
              "lat": city_coordinate.lat,
              "lon": city_coordinate.long
            },
            "city_name": "city",
            "country_code": "country_id",
            "country_coordinate": {
              "lat": country_coordinate.lat,
              "lon": country_coordinate.long
            },
            "country_name": "country",
            "district_coordinate": {
              "lat": district_coordinate.lat,
              "lon": district_coordinate.long
            },
            "district_name": "district",
            "location_coordinate": {
              "lat": coordinate.lat,
              "lon": coordinate.long
            },
            "location_name": "address",
            "province_coordinate": {
              "lat": province_coordinate.lat,
              "lon": province_coordinate.long
            },
            "province_name": "province",
            "sub_district_coordinate": {
              "lat": subdistrict_coordinate.lat,
              "lon": subdistrict_coordinate.long
            },
            "sub_district_name": "subdistrict",
            "province_code": "province_id",
            "district_code": "district_id",
            "city_code": "city_id",
            "subdistrict_code": "subdistrict_id"
        }
        """

        location = jmespath.search(pattern, location)
        return self.remove_nulls(location)
