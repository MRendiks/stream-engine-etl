import argparse
import json
import os
import sys

from dotenv import load_dotenv
from loguru import logger

from component import Wrapper
from service.mongo import MongoDB

load_dotenv()


def get_config(config_name):
    uri = os.getenv("MONGO_URI")
    if not uri:
        uri = f"mongodb://{os.getenv('MONGO_USER')}:{os.getenv('MONGO_PASS')}@{os.getenv('MONGO_HOST')}:{os.getenv('MONGO_PORT')}"

    mongo = MongoDB(
        uri=uri,
        database_name=os.getenv('MONGO_DB'),
        uri_mode=os.getenv('MONGO_URI')
    )
    coll = mongo.get_database()[os.getenv('MONGO_COLLECTION')]

    config_ = coll.find_one({"_id": config_name})

    return config_


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Argument parser for config handling.")
    
    parser.add_argument('-c', '--config_name', type=str, required=True,
                        help='config file name if --is-file or _id of config in mongo collection')
    parser.add_argument('-l', '--log-level', type=str, default="INFO")
    parser.add_argument('--is-file', action="store_true")

    args = parser.parse_args()
    sentry = os.getenv('SENTRY_DSN')

    if args.is_file:
        with open(f"{args.config_name}.json", 'r') as f:
            config = json.loads(f.read())
    else:
        config = get_config(args.config_name)

    logger.remove()
    logger.add(sys.stdout, level=args.log_level)

    if not config.get("sentry") and sentry:
        config["sentry"] = {"dsn": sentry, "send_default_pii": True}

    engine = Wrapper(**config)
    engine.run()
