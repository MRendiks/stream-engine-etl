import requests
import time
from loguru import logger


DEFAULT_HEADER = {
    "accept": "application/json",
    "Content-Type": "application/json",
}


class HTTPRequestService:
    @staticmethod
    def post_request(url, payload, max_retries=3, delay_seconds=1):
        attempt = 0
        while attempt < max_retries:
            try:
                response = requests.post(
                    url,
                    json=payload,
                    headers=DEFAULT_HEADER,
                )
                response.raise_for_status()
                if response.status_code == 200:
                    result = response.json()
                    return result
                
            except requests.exceptions.RequestException as e:
                attempt += 1
                logger.warning(f"Attempt {attempt} failed: {str(e)}")
                
                if attempt < max_retries:
                    logger.info(f"Retrying in {delay_seconds} seconds...")
                    time.sleep(delay_seconds)
                else:
                    logger.error(f"All {max_retries} attempts failed. Last error: {str(e)}")
                    return None
                    
        return None

    @staticmethod
    def get_request(url, params, **kwargs):
        headers = DEFAULT_HEADER | kwargs.get("headers", dict())

        with requests.Session() as session:
            response = session.get(url, params=params, headers=headers)

            response.raise_for_status()
            return response.json()
