#!/usr/bin/env python3
"""
Database migration: Add conversations and messages tables for chat functionality
"""

import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("NEON_DATABASE_URL") or os.getenv("DATABASE_URL")

if not DATABASE_URL:
    print("ERROR: DATABASE_URL or NEON_DATABASE_URL not set")
    exit(1)

def migrate():
    """Apply database migration"""
    print(f"Connecting to database: {DATABASE_URL[:50]}...")

    try:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor()

        # Check if conversations table exists
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'conversations'
            );
        """)
        
        if cur.fetchone()[0]:
            print("✓ conversations table already exists")
        else:
            print("Creating conversations table...")
            cur.execute("""
                CREATE TABLE conversations (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                    title VARCHAR(200)
                );
            """)
            
            # Create indexes for efficient queries
            cur.execute("CREATE INDEX idx_conversations_user_id ON conversations(user_id);")
            cur.execute("CREATE INDEX idx_conversations_created_at ON conversations(created_at DESC);")
            
            print("✓ Created conversations table with indexes")

        # Check if messages table exists
        cur.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'messages'
            );
        """)
        
        if cur.fetchone()[0]:
            print("✓ messages table already exists")
        else:
            print("Creating messages table...")
            cur.execute("""
                CREATE TABLE messages (
                    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
                    user_id UUID NOT NULL REFERENCES users(id),
                    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
                    content TEXT NOT NULL,
                    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
                    sequence_number INTEGER NOT NULL
                );
            """)
            
            # Create indexes for efficient queries
            cur.execute("CREATE INDEX idx_messages_conversation_id ON messages(conversation_id, sequence_number ASC);")
            cur.execute("CREATE INDEX idx_messages_user_id ON messages(user_id);")
            
            print("✓ Created messages table with indexes")

        conn.commit()
        cur.close()
        conn.close()

        print("\n✓ Migration completed successfully!")
        return 0

    except Exception as e:
        print(f"\n✗ Migration failed: {e}")
        return 1

if __name__ == "__main__":
    exit(migrate())