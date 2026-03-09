#!/usr/bin/env python3
"""
Drop all tables and reinitialize the database schema.
"""

import os
import sys
from dotenv import load_dotenv

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

def drop_and_init_db():
    """Drop all tables and reinitialize the database."""
    from sqlmodel import SQLModel, create_engine, Session, text
    from app.config import settings
    from models.user import User
    from models.todo import Todo
    from models.task import Task
    from models.conversation import Conversation
    from models.message import Message
    
    print("[INFO] Starting database cleanup and reinitialization...")
    print(f"[INFO] Database URL: {settings.database_url[:50]}...")
    
    # Create engine
    engine = create_engine(
        settings.database_url,
        echo=False,
        pool_pre_ping=True,
        pool_size=20,
        max_overflow=30,
        pool_recycle=3600,
        connect_args={
            "keepalives_idle": 30,
            "keepalives_interval": 10,
            "keepalives_count": 3,
        } if "postgresql" in settings.database_url else {}
    )
    
    try:
        print("\n[INFO] Dropping all existing tables...")
        SQLModel.metadata.drop_all(engine)
        print("[SUCCESS] All tables dropped!")

        print("\n[INFO] Creating new tables with updated schema...")
        SQLModel.metadata.create_all(engine)
        print("[SUCCESS] Database tables created successfully!")

        # Test connection
        with Session(engine) as session:
            print("\n[INFO] Testing database connection...")
            session.exec(text("SELECT 1"))
            print("[SUCCESS] Database connection successful!")

        print("\n[SUCCESS] Database reinitialization completed successfully!")
        return True

    except Exception as e:
        print(f"\n[ERROR] Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = drop_and_init_db()
    sys.exit(0 if success else 1)
