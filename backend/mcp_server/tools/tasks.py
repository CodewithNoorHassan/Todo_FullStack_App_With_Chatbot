"""
MCP Task Tools

Implements all 5 required MCP tools for task operations:
- add_task
- list_tasks
- update_task
- complete_task
- delete_task

Per constitution, ALL task operations MUST go through these tools.
"""

import uuid
from datetime import datetime, timezone
from typing import Optional
from mcp.types import Tool
from sqlmodel import select

from mcp_server.tools.auth import validate_jwt_token
from mcp_server.tools.db import get_db_session
from mcp_server.tools.errors import (
    AuthenticationError,
    UnauthorizedError,
    NotFoundError,
    ValidationError,
    DatabaseError,
)
from models.user import User
from models.task import Task, TaskCreate, TaskStatus, TaskPriority


def get_mcp_tools() -> list[Tool]:
    """
    Get all MCP task tool definitions.
    
    Returns:
        List of Tool definitions for MCP protocol
    """
    return [
        Tool(
            name="add_task",
            description="Create a new task for the authenticated user. Returns the created task with ID.",
            inputSchema={
                "type": "object",
                "properties": {
                    "jwt_token": {
                        "type": "string",
                        "description": "JWT authentication token from Better Auth"
                    },
                    "title": {
                        "type": "string",
                        "minLength": 1,
                        "maxLength": 255,
                        "description": "Task title (required)"
                    },
                    "description": {
                        "type": "string",
                        "maxLength": 10000,
                        "description": "Optional task description"
                    },
                    "status": {
                        "type": "string",
                        "enum": ["TODO", "IN_PROGRESS", "COMPLETED", "BLOCKED"],
                        "default": "TODO",
                        "description": "Initial task status"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["LOW", "MEDIUM", "HIGH", "URGENT"],
                        "default": "MEDIUM",
                        "description": "Task priority level"
                    },
                    "due_date": {
                        "type": "string",
                        "format": "date-time",
                        "description": "Optional due date in ISO 8601 format"
                    },
                    "todo_id": {
                        "type": "string",
                        "format": "uuid",
                        "description": "Optional todo list ID to associate with"
                    }
                },
                "required": ["jwt_token", "title"]
            }
        ),
        Tool(
            name="list_tasks",
            description="List tasks for the authenticated user with optional filtering and pagination.",
            inputSchema={
                "type": "object",
                "properties": {
                    "jwt_token": {
                        "type": "string",
                        "description": "JWT authentication token"
                    },
                    "status": {
                        "type": "array",
                        "items": {
                            "type": "string",
                            "enum": ["TODO", "IN_PROGRESS", "COMPLETED", "BLOCKED"]
                        },
                        "description": "Filter by status values (array)"
                    },
                    "priority": {
                        "type": "array",
                        "items": {
                            "type": "string",
                            "enum": ["LOW", "MEDIUM", "HIGH", "URGENT"]
                        },
                        "description": "Filter by priority values (array)"
                    },
                    "search": {
                        "type": "string",
                        "description": "Search in title and description"
                    },
                    "todo_id": {
                        "type": "string",
                        "format": "uuid",
                        "description": "Filter by todo list ID"
                    },
                    "skip": {
                        "type": "integer",
                        "default": 0,
                        "minimum": 0,
                        "description": "Number of records to skip (pagination)"
                    },
                    "limit": {
                        "type": "integer",
                        "default": 20,
                        "minimum": 1,
                        "maximum": 500,
                        "description": "Maximum number of records to return"
                    },
                    "sort_by": {
                        "type": "string",
                        "default": "created_at",
                        "enum": ["created_at", "updated_at", "due_date", "title", "status", "priority"],
                        "description": "Field to sort by"
                    },
                    "sort_order": {
                        "type": "string",
                        "default": "desc",
                        "enum": ["asc", "desc"],
                        "description": "Sort order (ascending or descending)"
                    }
                },
                "required": ["jwt_token"]
            }
        ),
        Tool(
            name="update_task",
            description="Update an existing task. Only provided fields will be updated.",
            inputSchema={
                "type": "object",
                "properties": {
                    "jwt_token": {
                        "type": "string",
                        "description": "JWT authentication token"
                    },
                    "task_id": {
                        "type": "string",
                        "format": "uuid",
                        "description": "ID of the task to update"
                    },
                    "title": {
                        "type": "string",
                        "minLength": 1,
                        "maxLength": 255,
                        "description": "New task title"
                    },
                    "description": {
                        "type": "string",
                        "maxLength": 10000,
                        "description": "New task description"
                    },
                    "status": {
                        "type": "string",
                        "enum": ["TODO", "IN_PROGRESS", "COMPLETED", "BLOCKED"],
                        "description": "New task status"
                    },
                    "priority": {
                        "type": "string",
                        "enum": ["LOW", "MEDIUM", "HIGH", "URGENT"],
                        "description": "New task priority"
                    },
                    "due_date": {
                        "type": "string",
                        "format": "date-time",
                        "description": "New due date"
                    }
                },
                "required": ["jwt_token", "task_id"]
            }
        ),
        Tool(
            name="complete_task",
            description="Mark a task as completed. Sets status to COMPLETED and records completion timestamp.",
            inputSchema={
                "type": "object",
                "properties": {
                    "jwt_token": {
                        "type": "string",
                        "description": "JWT authentication token"
                    },
                    "task_id": {
                        "type": "string",
                        "format": "uuid",
                        "description": "ID of the task to complete"
                    }
                },
                "required": ["jwt_token", "task_id"]
            }
        ),
        Tool(
            name="delete_task",
            description="Permanently delete a task. This action cannot be undone.",
            inputSchema={
                "type": "object",
                "properties": {
                    "jwt_token": {
                        "type": "string",
                        "description": "JWT authentication token"
                    },
                    "task_id": {
                        "type": "string",
                        "format": "uuid",
                        "description": "ID of the task to delete"
                    }
                },
                "required": ["jwt_token", "task_id"]
            }
        ),
    ]


async def call_task_tool(name: str, arguments: dict) -> dict:
    """
    Route tool calls to appropriate handler.
    
    Args:
        name: Name of the tool to call
        arguments: Tool arguments
        
    Returns:
        Tool execution result as dictionary
        
    Raises:
        ValueError: If tool name is unknown
    """
    handlers = {
        "add_task": add_task,
        "list_tasks": list_tasks,
        "update_task": update_task,
        "complete_task": complete_task,
        "delete_task": delete_task,
    }
    
    handler = handlers.get(name)
    if not handler:
        raise ValueError(f"Unknown tool: {name}")
    
    return await handler(**arguments)


async def add_task(
    jwt_token: str,
    title: str,
    description: Optional[str] = None,
    status: Optional[str] = "TODO",
    priority: Optional[str] = "MEDIUM",
    due_date: Optional[str] = None,
    todo_id: Optional[str] = None,
) -> dict:
    """
    Create a new task for the authenticated user.
    
    Args:
        jwt_token: JWT authentication token
        title: Task title (required)
        description: Optional task description
        status: Task status (default: TODO)
        priority: Task priority (default: MEDIUM)
        due_date: Optional due date in ISO format
        todo_id: Optional todo list ID
        
    Returns:
        Created task data as dictionary
    """
    # Validate JWT and get user info
    user_data = validate_jwt_token(jwt_token)
    
    # Validate title
    if not title or len(title.strip()) == 0:
        raise ValidationError("Title is required")
    if len(title) > 255:
        raise ValidationError("Title must be less than 255 characters")
    
    # Validate status enum
    if status not in [s.value for s in TaskStatus]:
        raise ValidationError(f"Invalid status: {status}")
    
    # Validate priority enum
    if priority not in [p.value for p in TaskPriority]:
        raise ValidationError(f"Invalid priority: {priority}")
    
    try:
        with get_db_session() as session:
            # Verify user exists
            user = session.get(User, uuid.UUID(user_data["user_id"]))
            if not user:
                raise NotFoundError("User not found")
            
            # Create task
            task = Task(
                user_id=user.id,
                title=title,
                description=description,
                status=TaskStatus(status),
                priority=TaskPriority(priority),
                due_date=datetime.fromisoformat(due_date) if due_date else None,
                todo_id=uuid.UUID(todo_id) if todo_id else None,
            )
            
            session.add(task)
            session.commit()
            session.refresh(task)
            
            # Return task data
            return {
                "success": True,
                "data": {
                    "id": str(task.id),
                    "user_id": str(task.user_id),
                    "title": task.title,
                    "description": task.description,
                    "status": task.status.value,
                    "priority": task.priority.value,
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "completed": task.completed,
                    "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat(),
                }
            }
            
    except NotFoundError:
        raise
    except Exception as e:
        raise DatabaseError(f"Failed to create task: {str(e)}")


async def list_tasks(
    jwt_token: str,
    status: Optional[list[str]] = None,
    priority: Optional[list[str]] = None,
    search: Optional[str] = None,
    todo_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    sort_by: str = "created_at",
    sort_order: str = "desc",
) -> dict:
    """
    List tasks for the authenticated user with filtering and pagination.
    
    Args:
        jwt_token: JWT authentication token
        status: Optional list of status values to filter by
        priority: Optional list of priority values to filter by
        search: Optional search term
        todo_id: Optional todo list ID to filter by
        skip: Number of records to skip
        limit: Maximum number of records to return
        sort_by: Field to sort by
        sort_order: Sort order (asc or desc)
        
    Returns:
        List of tasks with pagination metadata
    """
    # Validate JWT and get user info
    user_data = validate_jwt_token(jwt_token)
    
    try:
        with get_db_session() as session:
            # Build query
            query = select(Task).where(Task.user_id == uuid.UUID(user_data["user_id"]))
            
            # Apply filters
            if status:
                status_values = [TaskStatus(s) for s in status]
                query = query.where(Task.status.in_(status_values))
            
            if priority:
                priority_values = [TaskPriority(p) for p in priority]
                query = query.where(Task.priority.in_(priority_values))
            
            if search:
                search_pattern = f"%{search}%"
                query = query.where(
                    (Task.title.ilike(search_pattern)) |
                    (Task.description.ilike(search_pattern))
                )
            
            if todo_id:
                query = query.where(Task.todo_id == uuid.UUID(todo_id))
            
            # Apply sorting
            sort_column = getattr(Task, sort_by, Task.created_at)
            if sort_order == "desc":
                query = query.order_by(sort_column.desc())
            else:
                query = query.order_by(sort_column.asc())
            
            # Apply pagination
            query = query.offset(skip).limit(limit)
            
            # Execute query
            tasks = session.exec(query).all()
            
            # Get total count
            count_query = select(Task).where(Task.user_id == uuid.UUID(user_data["user_id"]))
            total = len(session.exec(count_query).all())
            
            # Return tasks
            return {
                "success": True,
                "data": {
                    "tasks": [
                        {
                            "id": str(task.id),
                            "user_id": str(task.user_id),
                            "title": task.title,
                            "description": task.description,
                            "status": task.status.value,
                            "priority": task.priority.value,
                            "due_date": task.due_date.isoformat() if task.due_date else None,
                            "completed": task.completed,
                            "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                            "created_at": task.created_at.isoformat(),
                            "updated_at": task.updated_at.isoformat(),
                        }
                        for task in tasks
                    ],
                    "total": total,
                    "skip": skip,
                    "limit": limit,
                }
            }
            
    except Exception as e:
        raise DatabaseError(f"Failed to list tasks: {str(e)}")


async def update_task(
    jwt_token: str,
    task_id: str,
    title: Optional[str] = None,
    description: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    due_date: Optional[str] = None,
) -> dict:
    """
    Update an existing task.
    
    Args:
        jwt_token: JWT authentication token
        task_id: ID of the task to update
        title: Optional new title
        description: Optional new description
        status: Optional new status
        priority: Optional new priority
        due_date: Optional new due date
        
    Returns:
        Updated task data as dictionary
    """
    # Validate JWT and get user info
    user_data = validate_jwt_token(jwt_token)
    
    try:
        with get_db_session() as session:
            # Get task
            task = session.get(Task, uuid.UUID(task_id))
            if not task:
                raise NotFoundError("Task not found")
            
            # Verify ownership
            if str(task.user_id) != user_data["user_id"]:
                raise UnauthorizedError("You don't have permission to update this task")
            
            # Update fields if provided
            if title is not None:
                if len(title) > 255:
                    raise ValidationError("Title must be less than 255 characters")
                task.title = title
            
            if description is not None:
                task.description = description
            
            if status is not None:
                if status not in [s.value for s in TaskStatus]:
                    raise ValidationError(f"Invalid status: {status}")
                task.status = TaskStatus(status)
            
            if priority is not None:
                if priority not in [p.value for p in TaskPriority]:
                    raise ValidationError(f"Invalid priority: {priority}")
                task.priority = TaskPriority(priority)
            
            if due_date is not None:
                task.due_date = datetime.fromisoformat(due_date)
            
            # Update timestamp
            task.updated_at = datetime.now(timezone.utc)
            
            session.add(task)
            session.commit()
            session.refresh(task)
            
            return {
                "success": True,
                "data": {
                    "id": str(task.id),
                    "user_id": str(task.user_id),
                    "title": task.title,
                    "description": task.description,
                    "status": task.status.value,
                    "priority": task.priority.value,
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "completed": task.completed,
                    "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                    "created_at": task.created_at.isoformat(),
                    "updated_at": task.updated_at.isoformat(),
                }
            }
            
    except (NotFoundError, UnauthorizedError, ValidationError):
        raise
    except Exception as e:
        raise DatabaseError(f"Failed to update task: {str(e)}")


async def complete_task(jwt_token: str, task_id: str) -> dict:
    """
    Mark a task as completed.
    
    Args:
        jwt_token: JWT authentication token
        task_id: ID of the task to complete
        
    Returns:
        Updated task data as dictionary
    """
    # Validate JWT and get user info
    user_data = validate_jwt_token(jwt_token)
    
    try:
        with get_db_session() as session:
            # Get task
            task = session.get(Task, uuid.UUID(task_id))
            if not task:
                raise NotFoundError("Task not found")
            
            # Verify ownership
            if str(task.user_id) != user_data["user_id"]:
                raise UnauthorizedError("You don't have permission to complete this task")
            
            # Mark as completed
            task.status = TaskStatus.COMPLETED
            task.completed = True
            task.completed_at = datetime.now(timezone.utc)
            task.updated_at = datetime.now(timezone.utc)
            
            session.add(task)
            session.commit()
            session.refresh(task)
            
            return {
                "success": True,
                "data": {
                    "id": str(task.id),
                    "status": task.status.value,
                    "completed": task.completed,
                    "completed_at": task.completed_at.isoformat(),
                    "updated_at": task.updated_at.isoformat(),
                }
            }
            
    except (NotFoundError, UnauthorizedError):
        raise
    except Exception as e:
        raise DatabaseError(f"Failed to complete task: {str(e)}")


async def delete_task(jwt_token: str, task_id: str) -> dict:
    """
    Permanently delete a task.
    
    Args:
        jwt_token: JWT authentication token
        task_id: ID of the task to delete
        
    Returns:
        Deletion confirmation as dictionary
    """
    # Validate JWT and get user info
    user_data = validate_jwt_token(jwt_token)
    
    try:
        with get_db_session() as session:
            # Get task
            task = session.get(Task, uuid.UUID(task_id))
            if not task:
                raise NotFoundError("Task not found")
            
            # Verify ownership
            if str(task.user_id) != user_data["user_id"]:
                raise UnauthorizedError("You don't have permission to delete this task")
            
            # Delete task
            session.delete(task)
            session.commit()
            
            return {
                "success": True,
                "data": {
                    "message": "Task deleted successfully",
                    "deleted_task_id": task_id,
                }
            }
            
    except (NotFoundError, UnauthorizedError):
        raise
    except Exception as e:
        raise DatabaseError(f"Failed to delete task: {str(e)}")
