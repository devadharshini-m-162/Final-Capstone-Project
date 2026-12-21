from pymongo import MongoClient
from pymongo.database import Database
from typing import Optional

from util.property_util import PropertyUtil


class MongoUtil:
    """Helper to obtain the MongoDB database object from config.ini."""

    _client: Optional[MongoClient] = None

    @staticmethod
    def get_database(config_file: str = "config.ini") -> Database:
        cfg = PropertyUtil.get_mongo_config(config_file)
        if MongoUtil._client is None:
            MongoUtil._client = MongoClient(cfg["uri"], serverSelectionTimeoutMS=2000)
        return MongoUtil._client[cfg["database"]]
