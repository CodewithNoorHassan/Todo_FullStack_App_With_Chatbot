#!/usr/bin/env python3
"""
Migration script to fix user table id column from integer to UUID.
"""
import os
from dotenv import load_dotenv
from sqlalchemy import text, create_engine
import sys
import uuid

# Load environment variables from .env file
env_path = os.path.join(os.path.dirname(__file__), '.env')
print(f"Loading environment from {env_path}...")
load_dotenv(env_path)

def fix_user_id_column():
    """Fix user table id column to be UUID type."""
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        print("ERROR: DATABASE_URL environment variable not set!")
        return False

    print("Fixing user table id column to UUID type...")
    print(f"Using database: {database_url[:50]}...")

    try:
        engine = create_engine(database_url)

        with engine.begin() as connection:
            # Check current id column type
            print("Checking current id column type...")
            result = connection.execute(
                text("""
                    SELECT data_type, udt_name 
                    FROM information_schema.columns 
                    WHERE table_name='user' AND column_name='id'
                """)
            )
            row = result.fetchone()
            if row:
                print(f"Current id type: {row[0]} ({row[1]})")
            
            # Drop all dependent tables first (in correct order due to foreign keys)
            print("Dropping dependent tables...")
            
            # Drop tables that reference user.id
            tables_to_drop = [
                'task',
                'todo', 
                'message',
                'conversation',
                'user'
            ]
            
            for table in tables_to_drop:
                try:
                    print(f"  Dropping table {table} if exists...")
                    connection.execute(
                        text(f"DROP TABLE IF EXISTS \"{table}\" CASCADE")
                    )
                except Exception as e:
                    print(f"  Warning dropping {table}: {e}")
            
            # Recreate user table with correct UUID id
            print("Recreating user table with UUID id...")
            connection.execute(
                text("""
                    CREATE TABLE "user" (
                        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                        external_user_id VARCHAR(255) UNIQUE,
                        email VARCHAR(255) NOT NULL UNIQUE,
                        name VARCHAR(255),
                        hashed_password VARCHAR(500),
                        created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    )
                """)
            )
            
            # Create index on created_at
            print("Creating index on created_at...")
            connection.execute(
                text("CREATE INDEX idx_user_created_at ON \"user\" (created_at)")
            )
            
            print("User table recreated successfully!")

        print("Migration completed successfully!")
        return True

    except Exception as e:
        print(f"Error during migration: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = fix_user_id_column()
    sys.exit(0 if success else 1)
