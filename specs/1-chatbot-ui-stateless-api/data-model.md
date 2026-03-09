# Data Model: Chatbot UI & Stateless Chat API Foundation

## Entities

### Conversation
Represents a single chat session with a unique ID, user association, and metadata.

#### Fields
- `id` (UUID, Primary Key): Unique identifier for the conversation
- `user_id` (UUID, Foreign Key): Reference to the user who owns the conversation
- `created_at` (DateTime): Timestamp when conversation was created
- `updated_at` (DateTime): Timestamp when conversation was last updated
- `title` (String, optional, max length 200): Auto-generated title based on first message or topic

#### Relationships
- One-to-many with Message entity (one conversation can have many messages)

#### Validation Rules
- `user_id` must reference an existing user in the system
- `created_at` is set automatically on creation
- `updated_at` is updated automatically when conversation is modified
- `title` is optional but if provided, must be between 1-200 characters

#### State Transitions
- Created when first message is sent by a user
- Updated when new messages are added to the conversation
- Remains active until explicitly deleted by user

### Message
Represents an individual chat message within a conversation.

#### Fields
- `id` (UUID, Primary Key): Unique identifier for the message
- `conversation_id` (UUID, Foreign Key): Reference to the parent conversation
- `user_id` (UUID, Foreign Key): Reference to the user who sent the message
- `role` (String, required): Either "user" or "assistant"
- `content` (Text, required): The actual message content (up to 10,000 characters)
- `timestamp` (DateTime): When the message was created
- `sequence_number` (Integer): Sequential position of the message in the conversation

#### Relationships
- Many-to-one with Conversation entity (many messages belong to one conversation)
- Many-to-one with User entity (many messages associated with one user)

#### Validation Rules
- `conversation_id` must reference an existing conversation
- `user_id` must reference an existing user
- `role` must be either "user" or "assistant"
- `content` must be between 1-10,000 characters
- `timestamp` is set automatically on creation
- `sequence_number` is assigned based on order in conversation

#### State Transitions
- Created when a new message is added to a conversation
- Immutable after creation (no updates to content allowed)

## Database Schema

```sql
-- Conversation table
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    title VARCHAR(200)
);

-- Index for efficient user conversation lookup
CREATE INDEX idx_conversations_user_id ON conversations(user_id);

-- Index for efficient sorting by creation date
CREATE INDEX idx_conversations_created_at ON conversations(created_at DESC);

-- Message table
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id),
    role VARCHAR(20) NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    sequence_number INTEGER NOT NULL
);

-- Index for efficient conversation message lookup
CREATE INDEX idx_messages_conversation_id ON messages(conversation_id, sequence_number ASC);

-- Index for efficient user message lookup
CREATE INDEX idx_messages_user_id ON messages(user_id);
```

## SQLModel Implementation

```python
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional, TYPE_CHECKING
import uuid

if TYPE_CHECKING:
    from models.user import User  # Assuming user model exists


class ConversationBase(SQLModel):
    title: Optional[str] = Field(default=None, max_length=200)


class Conversation(ConversationBase, table=True):
    __tablename__ = "conversations"
    
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationship to messages
    messages: list["Message"] = Relationship(
        back_populates="conversation",
        sa_relationship_kwargs={"cascade": "all, delete-orphan"}
    )


class MessageBase(SQLModel):
    role: str = Field(regex="^(user|assistant)$")  # Using regex for validation
    content: str = Field(min_length=1, max_length=10000)
    sequence_number: int


class Message(MessageBase, table=True):
    __tablename__ = "messages"
    
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    conversation_id: uuid.UUID = Field(foreign_key="conversations.id")
    user_id: uuid.UUID = Field(foreign_key="users.id")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    conversation: Conversation = Relationship(back_populates="messages")
    user: "User" = Relationship()  # Assuming user model exists
```

## Data Access Patterns

### Common Queries

1. **Get all conversations for a user**
   ```sql
   SELECT * FROM conversations WHERE user_id = ? ORDER BY updated_at DESC;
   ```

2. **Get all messages in a conversation ordered chronologically**
   ```sql
   SELECT * FROM messages WHERE conversation_id = ? ORDER BY sequence_number ASC;
   ```

3. **Create a new conversation**
   ```sql
   INSERT INTO conversations (user_id, title) VALUES (?, ?) RETURNING id;
   ```

4. **Add a message to a conversation**
   ```sql
   INSERT INTO messages (conversation_id, user_id, role, content, sequence_number) 
   VALUES (?, ?, ?, ?, ?) RETURNING id;
   ```

## Migration Strategy

### Forward Migration
1. Create `conversations` table with all required fields
2. Create `messages` table with all required fields
3. Add indexes for efficient querying
4. Update existing user authentication to support chat endpoints

### Rollback Migration
1. Drop indexes on `messages` and `conversations` tables
2. Drop `messages` table
3. Drop `conversations` table

## Data Retention Policy

- Conversation and message data retained as long as user account exists
- Automatic cleanup of orphaned records through foreign key constraints
- Soft-delete option could be implemented later if needed for compliance