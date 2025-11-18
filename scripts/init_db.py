"""
Database Initialization Script
Run this to setup the database and create tables
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import mysql.connector
from src.config import DB_CONFIG
from src.logger import setup_logger

logger = setup_logger(__name__)


def init_database():
    """Initialize database and tables"""
    try:
        # Connect to MySQL without database
        conn = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG.get("password", ""),
            port=DB_CONFIG.get("port", 3306),
        )
        cursor = conn.cursor()

        # Read SQL script
        sql_file = Path(__file__).parent / "01_setup_database.sql"
        with open(sql_file, "r", encoding="utf-8") as f:
            sql_script = f.read()

        # Split and execute statements
        statements = [s.strip() for s in sql_script.split(";") if s.strip()]
        for statement in statements:
            if statement and not statement.startswith("--"):
                try:
                    cursor.execute(statement)
                    logger.info(f"Executed: {statement[:50]}...")
                except mysql.connector.Error as err:
                    logger.error(f"Error executing statement: {err}")

        conn.commit()
        cursor.close()
        conn.close()

        logger.info("Database initialized successfully!")
        print("✓ Database initialized successfully!")
        return True
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        print(f"✗ Error: {e}")
        return False


if __name__ == "__main__":
    init_database()
