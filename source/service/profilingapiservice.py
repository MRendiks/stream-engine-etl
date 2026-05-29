import requests
from loguru import logger
import os
from dotenv import load_dotenv
load_dotenv()


class ProfilingAPIService:
    @staticmethod
    def post_profiling(data: dict):
        api_profiling_url = os.getenv('PROFILING_API_URL')
        try:
            response = requests.post(
                api_profiling_url,
                json=data,
                headers={
                    "accept": "application/json",
                    "Content-Type": "application/json",
                },
            )
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(
                    f"Error from profiling API: {response.status_code} - {response.text}"
                )
                return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to hit the profiling API: {str(e)}")
            return None
