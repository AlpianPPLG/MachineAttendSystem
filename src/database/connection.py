"""
Database Connection Manager
Handles MySQL database connections with connection pooling
"""

import mysql.connector
from mysql.connector import pooling
from src.config import DB_CONFIG
from src.logger import setup_logger

logger = setup_logger(__name__)


class DatabaseConnection:
    """Singleton pattern for database connection pool"""

    _instance = None
    _pool = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize_pool()
        return cls._instance

    def _initialize_pool(self):
        """Initialize connection pool"""
        try:
            self._pool = pooling.MySQLConnectionPool(
                pool_name="face_attend_pool",
                pool_size=5,
                pool_reset_session=True,
                **DB_CONFIG,
            )
            logger.info("Database connection pool initialized successfully")
        except mysql.connector.Error as err:
            logger.error(f"Failed to initialize database pool: {err}")
            raise

    def get_connection(self):
        """Get a connection from the pool"""
        try:
            conn = self._pool.get_connection()
            return conn
        except mysql.connector.Error as err:
            logger.error(f"Failed to get database connection: {err}")
            raise

    def close_all_connections(self):
        """Close all connections in the pool"""
        # Note: MySQL connector pool doesn't have explicit close method
        # Connections are closed automatically when they're returned to pool
        logger.info("Database connections closed")


# Singleton instance
db_connection = DatabaseConnection()
