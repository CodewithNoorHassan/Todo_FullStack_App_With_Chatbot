#!/usr/bin/env python3
"""
Migration script to add created_at column to user table.
"""
import os
from dotenv import load_dotenv
from sqlalchemy import text, create_engine
import sys

# Load environment variables from .env file
env_path = os.path.join(os.path.dirname(__file__), '.env')
print(f"Loading environment from {env_path}...")
load_dotenv(env_path)

def add_created_at_column():
    """Add created_at column to user table."""
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        print("ERROR: DATABASE_URL environment variable not set!")
        print("Please set DATABASE_URL before running this migration.")
        return False

    print("Adding created_at column to user table...")
    print(f"Using database: {database_url[:50]}...")

    try:
        engine = create_engine(database_url)

        with engine.begin() as connection:
            # Check if column already exists
            print("Checking if created_at column exists...")
            result = connection.execute(
                text("""
                    SELECT column_name 
                    FROM information_schema.columns 
                    WHERE table_name='user' AND column_name='created_at'
                """)
            )

            if result.fetchone():
                print("WARNING: created_at column already exists, skipping migration...")
                return True
            
            # Add the created_at column with default value
            print("Adding created_at column...")
            connection.execute(
                text("""
                    ALTER TABLE "user" 
                    ADD COLUMN created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
                """)
            )
            
            # Add index on created_at for better query performance
            print("Adding index on created_at...")
            connection.execute(
                text("""
                    CREATE INDEX IF NOT EXISTS idx_user_created_at ON "user" (created_at)
                """)
            )
            
            print("Column added successfully!")

        print("Migration completed successfully!")
        return True

    except Exception as e:
        print(f"Error during migration: {e}")
        return False

if __name__ == "__main__":
    success = add_created_at_column()
    sys.exit(0 if success else 1)
