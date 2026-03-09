import uuid
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, TYPE_CHECKING
from pydantic import BaseModel
from datetime import datetime

if TYPE_CHECKING:
    from models.conversation import Conversation
    from models.message import Message
    from models.todo import Todo
    from models.task import Task


class User(SQLModel, table=True):
    """
    User model representing users in the application.
    """
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    external_user_id: Optional[str] = Field(default=None, max_length=255, unique=True, nullable=True)  # ID from Better Auth (optional)
    email: str = Field(max_length=255, unique=True)  # Changed to unique (correct parameter name)
    name: Optional[str] = Field(default=None, max_length=255)
    hashed_password: Optional[str] = Field(default=None, max_length=500)  # Password hash
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)

    # Relationships
    conversations: list["Conversation"] = Relationship(back_populates="user")
    messages: list["Message"] = Relationship(back_populates="user")
    todos: list["Todo"] = Relationship(back_populates="user")
    tasks: list["Task"] = Relationship(back_populates="user")


class TokenData(BaseModel):
    """
    Token data model for storing user information in JWT tokens.
    """
    email: Optional[str] = None