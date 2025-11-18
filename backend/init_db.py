"""
Database initialization script for CyberBOT backend.
Creates the necessary tables if they don't exist.
"""
import sqlite3
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parent
db_path = ROOT_DIR / "data.db"


def init_db():
    """Initialize the database with necessary tables."""
    logger.info(f"Initializing database at: {db_path}")
    
    conn = sqlite3.connect(db_path)
    try:
        # Create users table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                username TEXT UNIQUE NOT NULL,
                hashed_password TEXT NOT NULL
            );
        ''')
        logger.info("✅ Users table created/verified")
        
        # Create qa_pairs table
        conn.execute('''
            CREATE TABLE IF NOT EXISTS qa_pairs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                validation_result TEXT,
                confidence_score REAL,
                FOREIGN KEY(user_id) REFERENCES users(id)
            );
        ''')
        logger.info("✅ QA pairs table created/verified")
        
        conn.commit()
        
        # Verify tables exist
        cursor = conn.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        logger.info(f"✅ Database initialized successfully. Tables: {[t[0] for t in tables]}")
        
    except Exception as e:
        logger.error(f"❌ Error initializing database: {e}")
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
