import configparser
import os
from typing import Dict


class PropertyUtil:
    """Reads database and MongoDB connection settings from config.ini."""

    @staticmethod
    def _get_config_path(config_file: str = "config.ini") -> str:
        if os.path.isabs(config_file):
            return config_file
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        return os.path.join(base_dir, config_file)

    @staticmethod
    def get_mysql_config(config_file: str = "config.ini") -> Dict[str, str]:
        parser = configparser.ConfigParser()
        path = PropertyUtil._get_config_path(config_file)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Configuration file not found: {path}")
        parser.read(path)
        mysql_sec = parser["mysql"]
        return {
            "host": mysql_sec.get("host", "localhost"),
            "port": int(mysql_sec.get("port", "3306")),
            "database": mysql_sec.get("database", "smart_building_db"),
            "user": mysql_sec.get("user", "root"),
            "password": mysql_sec.get("password", ""),
        }

    @staticmethod
    def get_connection_string(config_file: str = "config.ini") -> str:
        cfg = PropertyUtil.get_mysql_config(config_file)
        return (
            f"mysql://{cfg['user']}:***@{cfg['host']}:{cfg['port']}/{cfg['database']}"
        )

    @staticmethod
    def get_mongo_config(config_file: str = "config.ini") -> Dict[str, str]:
        parser = configparser.ConfigParser()
        path = PropertyUtil._get_config_path(config_file)
        if not os.path.exists(path):
            raise FileNotFoundError(f"Configuration file not found: {path}")
        parser.read(path)
        mongo_sec = parser["mongodb"]
        return {
            "uri": mongo_sec.get("uri", "mongodb://localhost:27017/"),
            "database": mongo_sec.get("database", "smart_building_logs"),
        }
