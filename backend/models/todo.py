import uuid
from typing import Optional, TYPE_CHECKING
from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime

if TYPE_CHECKING:
    from models.user import User
    from models.task import Task


class TodoBase(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=2000)


class Todo(TodoBase, table=True):
    """Todo model representing todo lists"""
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", index=True)  # Updated to match user table name and use UUID
    completed: bool = Field(default=False)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: "User" = Relationship(back_populates="todos")
    tasks: list["Task"] = Relationship(back_populates="todo")


class TodoCreate(TodoBase):
    """Schema for creating a new todo"""
    pass


class TodoUpdate(SQLModel):
    """Schema for updating a todo"""
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=2000)


class TodoResponse(TodoBase):
    """Schema for todo response"""
    id: uuid.UUID
    user_id: uuid.UUID
    completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TodoListResponse(SQLModel):
    """Schema for todo list response with pagination"""
    todos: list["TodoResponse"]
    total: int
    skip: int
    limit: int