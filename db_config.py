import mysql.connector
from mysql.connector import Error
import os


def get_db_connection():
    """
    Create and return a MySQL connection.
    Uses environment variables for secure configuration.
    """
    return mysql.connector.connect(
        host=os.environ.get('DB_HOST', 'localhost'),
        user=os.environ.get('DB_USER', 'root'),
        password=os.environ.get('DB_PASSWORD', ''),  # set your password in .env
        database=os.environ.get('DB_NAME', 'chatbot_db'),
        autocommit=False,
    )
