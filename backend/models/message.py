from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import TYPE_CHECKING
import uuid

if TYPE_CHECKING:
    from models.conversation import Conversation  # Import Conversation model
    from models.user import User  # Assuming user model exists


class MessageBase(SQLModel):
    role: str = Field(regex="^(user|assistant)$")  # Using regex for validation
    content: str = Field(min_length=1, max_length=10000)
    sequence_number: int


class Message(MessageBase, table=True):
    __tablename__ = "messages"
    
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    conversation_id: uuid.UUID = Field(foreign_key="conversations.id")
    user_id: uuid.UUID = Field(foreign_key="user.id")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    # Relationships
    conversation: "Conversation" = Relationship(back_populates="messages")
    user: "User" = Relationship(back_populates="messages")  # Fixed to properly link to User model