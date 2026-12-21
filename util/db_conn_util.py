import mysql.connector
from mysql.connector.connection import MySQLConnection
from typing import Optional

from util.property_util import PropertyUtil


class DBConnUtil:
    """Manages a static MySQL database connection."""

    _connection: Optional[MySQLConnection] = None

    @staticmethod
    def get_connection(config_file: str = "config.ini") -> MySQLConnection:
        if DBConnUtil._connection is None or not DBConnUtil._connection.is_connected():
            cfg = PropertyUtil.get_mysql_config(config_file)
            # The application keeps one shared connection.  With MySQL's default
            # autocommit=False, even a read-only SELECT starts a transaction that
            # remains open after its cursor is closed.  Later operations such as
            # add_reading() explicitly start a multi-statement transaction and
            # would then fail with "Transaction already in progress".
            #
            # Individual multi-statement operations still call
            # start_transaction(), commit(), and rollback() explicitly.
            DBConnUtil._connection = mysql.connector.connect(**cfg, autocommit=True)
        return DBConnUtil._connection

    @staticmethod
    def close_connection() -> None:
        if DBConnUtil._connection is not None and DBConnUtil._connection.is_connected():
            DBConnUtil._connection.close()
            DBConnUtil._connection = None
