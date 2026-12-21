from datetime import datetime
from typing import Any, Dict, List, Optional

from pymongo.errors import PyMongoError
from util.mongo_util import MongoUtil


class MongoActivityDAO:
    """DAO for logging and querying business operations in MongoDB."""

    COLLECTION_NAME = "activity_log"

    def __init__(self, config_file: str = "config.ini"):
        self._config_file = config_file

    def _get_collection(self):
        db = MongoUtil.get_database(self._config_file)
        return db[self.COLLECTION_NAME]

    def log_activity(
        self,
        operation_name: str,
        record_id: Optional[int],
        performed_by: str,
        details: Dict[str, Any],
    ) -> bool:
        """Insert one activity document. Returns True if logged, False if MongoDB is unavailable."""
        doc = {
            "operation_name": operation_name,
            "record_id": record_id,
            "performed_by": performed_by,
            "timestamp": datetime.now(),
            "details": details,
        }
        try:
            self._get_collection().insert_one(doc)
            return True
        except PyMongoError:
            return False

    def find_by_record_id(self, record_id: int) -> List[Dict[str, Any]]:
        """Find activity documents matching a specific record_id."""
        try:
            return list(
                self._get_collection()
                .find({"record_id": record_id}, {"_id": 0})
                .sort("timestamp", -1)
            )
        except PyMongoError:
            return []

    def find_by_date_range(self, start_dt: datetime, end_dt: datetime) -> List[Dict[str, Any]]:
        """Find activity documents within [start_dt, end_dt]."""
        try:
            return list(
                self._get_collection()
                .find({"timestamp": {"$gte": start_dt, "$lte": end_dt}}, {"_id": 0})
                .sort("timestamp", -1)
            )
        except PyMongoError:
            return []

    def count_by_operation_type(self) -> List[Dict[str, Any]]:
        """Aggregate document counts per operation_name."""
        pipeline = [
            {"$group": {"_id": "$operation_name", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]
        try:
            return list(self._get_collection().aggregate(pipeline))
        except PyMongoError:
            return []
