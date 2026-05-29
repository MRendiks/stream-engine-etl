import json

import jmespath
from loguru import logger
from component.process.driver import ProcessDriver
from helper import mapping_builder, get_custom_function

from jmespath import search


class MappingProcessDriver(ProcessDriver):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
    def process(self, data: any):
        extracted_data = self.jmespath_config(data)
        all_result = extracted_data['all_result'].get('5w1h')
        location_detail = extracted_data['location_detail']
        police_jurisdiction = extracted_data['police_jurisdiction']
        event_relation = extracted_data['event_relation']
        ann_result_5w1h = extracted_data['ann_result_5w1h']
        updated_analysis = extracted_data['updated_analysis']
        data = {
            'id': data.get('id'),
            'event_category': data.get('event_category'),
            'explanation': data.get('explanation'),
            'analysis_5w1h': self.get_analysis_5w1h(all_result),
            'location_detail': self.get_location_detail(location_detail),
            'polda_name': self.get_police_jurisdiction_info(police_jurisdiction, 'polda_name'),
            'polres_name': self.get_police_jurisdiction_info(police_jurisdiction, 'polres_name'),
            'summary': data.get('summary'),
            'event_categories': search('parsed_event_analysis', data).get('event_category'),
            'event_scale': search('parsed_event_analysis', data).get('event_scale'),
            'event_explanation': search('parsed_event_analysis', data).get('event_explanation'),
            'event_summary': search('parsed_event_analysis', data).get('event_summary'),
            'alias_category': search('all_result', data).get('alias_category'),
            'event_title': search('all_result', data).get('event_title'),
            'scope': search('all_result', data).get('scope'),
            'main_event' : search('all_result', data).get('main_event'),
            'event_relation' : self.get_event_relation(event_relation),
            'relevance_score' : search('agentic_relevance_score',data),
            'relevance_reasons' : search('agentic_relevance_reasons',data),
            'recommendations' : search('agentic_recommendations',data),
            'relevant_agencies' : search('relevant_agencies',data),
            'raw_id' : search('raw',data).get('id'),
            'title' : search('raw',data).get('title'),
            'content' : search('raw',data).get('content'),
            'created_at' : search('raw',data).get('created_at'),
            'url' : search('raw',data).get('url'),
            'source' : search('raw',data).get('source'),
            'platform' : search('raw',data).get('platform'),
            'type' : search('raw',data).get('type'),
            'ann_result_5w1h' : self.get_ann_result_5w1h(ann_result_5w1h),
            'full_content' : search('raw',data).get('full_content'),
            'image' : search('raw.image',data),
            'targets' : updated_analysis.get('target_stakeholder'),
            'alert_level' : updated_analysis.get('alert_level'),
            'alert_level_explantion' : search('alert_level_explanation',updated_analysis),
            'preventive_measures' : search('preventive_measure',updated_analysis)
        }
        logger.info('successfully mapping data')
        return data

    def get_analysis_5w1h(self, all_result):
        return {
            'what': search('what', all_result),
            'when': search('when', all_result),
            'where': search('where', all_result),
            'who': search('who', all_result),
            'why': search('why', all_result),
            'how': search('how', all_result),
        }

    def validate_coordinates(self, lat, lon):
        if not isinstance(lat, float) or not isinstance(lon, float):
            logger.error(f"Invalid coordinate data. Latitude: {lat}, Longitude: {lon}")
            return False
        return True

    def process_coordinate(self, latitude, longitude):
        if self.validate_coordinates(latitude, longitude):
            return {'lat': latitude, 'lon': longitude}
        else:
            return {'lat': None, 'lon': None}

    def get_location_detail(self, location_detail):
        if isinstance(location_detail, str):
            try:
                location_detail = json.loads(location_detail)
            except json.JSONDecodeError:
                logger.error(f"Failed to parse location_detail: {location_detail}")
                return {}
        elif not isinstance(location_detail, dict):
            logger.error(f"Invalid location_detail format: {location_detail}")
            return {}

        coordinate = location_detail.get('coordinate', {})
        country_coordinate = location_detail.get('country_coordinate', {})
        province_coordinate = location_detail.get('province_coordinate', {})
        city_coordinate = location_detail.get('city_coordinate', {})
        district_coordinate = location_detail.get('district_coordinate', {})
        subdistrict_coordinate = location_detail.get('subdistrict_coordinate', {})

        return {
            'address': location_detail.get('address'),
            'coordinate': self.process_coordinate(
                coordinate.get('lat'),
                coordinate.get('long')
            ),
            'country_coordinate': self.process_coordinate(
                country_coordinate.get('lat'),
                country_coordinate.get('long')
            ),
            'province_coordinate': self.process_coordinate(
                province_coordinate.get('lat'),
                province_coordinate.get('long')
            ),
            'city_coordinate': self.process_coordinate(
                city_coordinate.get('lat'),
                city_coordinate.get('long')
            ),
            'district_coordinate': self.process_coordinate(
                district_coordinate.get('lat'),
                district_coordinate.get('long')
            ),
            'subdistrict_coordinate': self.process_coordinate(
                subdistrict_coordinate.get('lat'),
                subdistrict_coordinate.get('long')
            ),
            'country': location_detail.get('country'),
            'country_code': location_detail.get('country_id'),
            'province': location_detail.get('province'),
            'province_code': location_detail.get('province_id'),
            'city': location_detail.get('city'),
            'city_code': location_detail.get('city_id'),
            'district': location_detail.get('district'),
            'district_code': location_detail.get('district_id'),
        }



    def get_police_jurisdiction_info(self, police_jurisdiction, field):
        return search(f'[0].{field}', police_jurisdiction)

    
    def get_event_relation(self,event_relation):
        return {
            'source_location' : search('[0].source_location', event_relation),
            'target_location' : search('[0].target_location', event_relation),
            'relation_name' : search('[0].relation_name', event_relation),
            'relation_category' : search('[0].relation_category',event_relation),
            'impact_direction' : search('[0].impact_direction',event_relation),
            'reason_impact_direction' : search('[0].reason_impact_direction',event_relation),
            'source_impact' : search('[0].source_impact',event_relation),
            'possible_relation' : search('[0].possible_relation',event_relation)
        }   
    def get_ann_result_5w1h(self,ann_result_5w1h):
        return {
            'what': search('what', ann_result_5w1h),
            'when': search('when', ann_result_5w1h),
            'where': search('where', ann_result_5w1h),
            'who': search('who', ann_result_5w1h),
            'why': search('why', ann_result_5w1h),
            'how': search('how', ann_result_5w1h)
        }
    def jmespath_config(self,data):
        return {
            'all_result' : search('all_result',data),
            'location_detail' : search('location_detail[0]',data),
            'police_jurisdiction' : search('police_jurisdiction_area', data),
            'event_relation' : search('all_result',data).get('event_relation'),
            'ann_result_5w1h' : search('raw',data).get('ann_result_5w1h'),
            'updated_analysis' : search('raw_analysis_result.analysis_result.updated_analysis',data)
        }


class MappingGeneralProcessDDriver(ProcessDriver):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "mapping" in kwargs, "mapping parameter must be provided"
        self.mapping = mapping_builder(kwargs["mapping"], kwargs.get("initial_pattern"))
        self.jmespath_options = get_custom_function(**kwargs)

    def process(self, data: any):

        return jmespath.search(self.mapping, data, options=self.jmespath_options)
