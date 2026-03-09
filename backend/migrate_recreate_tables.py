#!/usr/bin/env python3
"""
Migration script to recreate all tables with correct schema.
"""
import os
from dotenv import load_dotenv
from sqlalchemy import text, create_engine
import sys

# Load environment variables from .env file
env_path = os.path.join(os.path.dirname(__file__), '.env')
print(f"Loading environment from {env_path}...")
load_dotenv(env_path)

def recreate_tables():
    """Recreate all tables with correct schema."""
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        print("ERROR: DATABASE_URL environment variable not set!")
        return False

    print("Recreating all tables with correct schema...")
    print(f"Using database: {database_url[:50]}...")

    try:
        engine = create_engine(database_url)

        with engine.begin() as connection:
            # Create conversations table
            print("Creating conversations table...")
            connection.execute(
                text("""
                    CREATE TABLE IF NOT EXISTS conversations (
                        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                        user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
                        title VARCHAR(200),
                        created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    )
                """)
            )
            
            # Create messages table
            print("Creating messages table...")
            connection.execute(
                text("""
                    CREATE TABLE IF NOT EXISTS messages (
                        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                        conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
                        user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
                        role VARCHAR(50) NOT NULL CHECK (role IN ('user', 'assistant')),
                        content VARCHAR(10000) NOT NULL,
                        sequence_number INTEGER NOT NULL,
                        timestamp TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    )
                """)
            )
            
            # Create index on messages
            connection.execute(
                text("CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages (conversation_id)")
            )
            connection.execute(
                text("CREATE INDEX IF NOT EXISTS idx_messages_user ON messages (user_id)")
            )
            
            # Create todo table
            print("Creating todo table...")
            connection.execute(
                text("""
                    CREATE TABLE IF NOT EXISTS todo (
                        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                        user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
                        title VARCHAR(255) NOT NULL,
                        description VARCHAR(2000),
                        completed BOOLEAN DEFAULT FALSE,
                        created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    )
                """)
            )
            
            # Create index on todo
            connection.execute(
                text("CREATE INDEX IF NOT EXISTS idx_todo_user ON todo (user_id)")
            )
            
            # Create task table
            print("Creating task table...")
            connection.execute(
                text("""
                    CREATE TABLE IF NOT EXISTS task (
                        id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                        user_id UUID NOT NULL REFERENCES "user"(id) ON DELETE CASCADE,
                        todo_id UUID REFERENCES todo(id) ON DELETE SET NULL,
                        title VARCHAR(255) NOT NULL,
                        description VARCHAR(10000),
                        status VARCHAR(50) DEFAULT 'TODO' CHECK (status IN ('TODO', 'IN_PROGRESS', 'COMPLETED', 'BLOCKED')),
                        priority VARCHAR(50) DEFAULT 'MEDIUM' CHECK (priority IN ('LOW', 'MEDIUM', 'HIGH', 'URGENT')),
                        due_date TIMESTAMP WITHOUT TIME ZONE,
                        completed BOOLEAN DEFAULT FALSE,
                        completed_at TIMESTAMP WITHOUT TIME ZONE,
                        created_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                        updated_at TIMESTAMP WITHOUT TIME ZONE DEFAULT CURRENT_TIMESTAMP
                    )
                """)
            )
            
            # Create index on task
            connection.execute(
                text("CREATE INDEX IF NOT EXISTS idx_task_user ON task (user_id)")
            )
            connection.execute(
                text("CREATE INDEX IF NOT EXISTS idx_task_todo ON task (todo_id)")
            )
            
            print("All tables recreated successfully!")

        print("Migration completed successfully!")
        return True

    except Exception as e:
        print(f"Error during migration: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = recreate_tables()
    sys.exit(0 if success else 1)
