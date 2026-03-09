# Data Model: MCP Task Tools

**Date**: 2026-02-23 | **Feature**: MCP Task Tools Integration

---

## Overview

This document describes the data models used by the MCP task tools. The models reuse existing SQLModel definitions to maintain consistency with the REST API.

---

## Entity: Task

### Definition

```python
class Task(TaskBase, table=True):
    """Task model representing individual tasks"""
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(foreign_key="user.id", index=True)
    todo_id: Optional[uuid.UUID] = Field(default=None, foreign_key="todo.id", index=True, nullable=True)
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=10000)
    status: TaskStatus = Field(default=TaskStatus.TODO)
    priority: TaskPriority = Field(default=TaskPriority.MEDIUM)
    due_date: Optional[datetime] = Field(default=None)
    completed: bool = Field(default=False)
    completed_at: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

### Fields

| Field | Type | Required | Default | Description |
|-------|------|----------|---------|-------------|
| id | uuid.UUID | Yes | auto | Primary key, auto-generated UUID |
| user_id | uuid.UUID | Yes | - | Foreign key to User table (ownership) |
| todo_id | Optional[uuid.UUID] | No | None | Optional link to Todo list |
| title | str | Yes | - | Task title (1-255 chars) |
| description | Optional[str] | No | None | Detailed description (max 10k chars) |
| status | TaskStatus | Yes | TODO | Current status (enum) |
| priority | TaskPriority | Yes | MEDIUM | Priority level (enum) |
| due_date | Optional[datetime] | No | None | Optional due date |
| completed | bool | Yes | False | Completion flag |
| completed_at | Optional[datetime] | No | None | Timestamp when completed |
| created_at | datetime | Yes | auto | Creation timestamp |
| updated_at | datetime | Yes | auto | Last update timestamp |

### Enums

#### TaskStatus

```python
class TaskStatus(str, Enum):
    TODO = "TODO"
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"
    BLOCKED = "BLOCKED"
```

#### TaskPriority

```python
class TaskPriority(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    URGENT = "URGENT"
```

### Relationships

| Relationship | Type | Description |
|--------------|------|-------------|
| user | Many-to-One | Task belongs to a User (owner) |
| todo | Many-to-One (Optional) | Task can belong to a Todo list |

### Validation Rules

1. **Title**: Required, 1-255 characters
2. **Description**: Optional, max 10,000 characters
3. **Status**: Must be one of: TODO, IN_PROGRESS, COMPLETED, BLOCKED
4. **Priority**: Must be one of: LOW, MEDIUM, HIGH, URGENT
5. **User ID**: Must reference existing user (foreign key constraint)
6. **Completed**: When set to True, completed_at should be set
7. **Due Date**: Optional, must be valid datetime if provided

---

## Entity: User (Reference)

### Definition (Simplified)

```python
class User(SQLModel, table=True):
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    email: str = Field(max_length=255, unique=True)
    name: Optional[str] = Field(default=None, max_length=255)
    hashed_password: Optional[str] = Field(default=None, max_length=500)
    created_at: datetime = Field(default_factory=datetime.utcnow, index=True)
```

### Role in MCP

- User ID is extracted from JWT token for authentication
- All task operations are scoped to the authenticated user
- User ownership is validated for every task operation

---

## State Transitions

### Task Status Flow

```
┌─────────────┐
│    TODO     │
└──────┬──────┘
       │
       ▼
┌─────────────┐     ┌─────────────┐
│ IN_PROGRESS │────▶│  COMPLETED  │
└──────┬──────┘     └─────────────┘
       │
       ▼
┌─────────────┐
│   BLOCKED   │
└─────────────┘
```

### Valid Transitions

| From | To | Allowed |
|------|-----|---------|
| TODO | IN_PROGRESS | ✅ Yes |
| TODO | BLOCKED | ✅ Yes |
| TODO | COMPLETED | ✅ Yes |
| IN_PROGRESS | TODO | ✅ Yes |
| IN_PROGRESS | COMPLETED | ✅ Yes |
| IN_PROGRESS | BLOCKED | ✅ Yes |
| BLOCKED | TODO | ✅ Yes |
| BLOCKED | IN_PROGRESS | ✅ Yes |
| BLOCKED | COMPLETED | ✅ Yes |
| COMPLETED | TODO | ✅ Yes (re-open) |
| COMPLETED | IN_PROGRESS | ✅ Yes (re-open) |

---

## MCP Tool Data Flow

### Create Task

```
Agent → MCP Tool (add_task)
   ↓
   Extract: title, description, status, priority, due_date
   Validate: Required fields, enum values
   Authenticate: JWT → user_id
   Database: INSERT INTO task (...)
   Return: Task object (as JSON)
```

### List Tasks

```
Agent → MCP Tool (list_tasks)
   ↓
   Extract: filters (status, priority, search, todo_id)
   Authenticate: JWT → user_id
   Database: SELECT * FROM task WHERE user_id = ?
   Return: List of Task objects (as JSON)
```

### Update Task

```
Agent → MCP Tool (update_task)
   ↓
   Extract: task_id, updates (title, description, status, priority, due_date)
   Authenticate: JWT → user_id
   Validate: Task exists AND belongs to user
   Database: UPDATE task SET ... WHERE id = ? AND user_id = ?
   Return: Updated Task object (as JSON)
```

### Complete Task

```
Agent → MCP Tool (complete_task)
   ↓
   Extract: task_id
   Authenticate: JWT → user_id
   Validate: Task exists AND belongs to user
   Database: UPDATE task SET status=COMPLETED, completed_at=NOW()
   Return: Updated Task object (as JSON)
```

### Delete Task

```
Agent → MCP Tool (delete_task)
   ↓
   Extract: task_id
   Authenticate: JWT → user_id
   Validate: Task exists AND belongs to user
   Database: DELETE FROM task WHERE id = ? AND user_id = ?
   Return: Success confirmation (as JSON)
```

---

## Database Schema

### Table: task

```sql
CREATE TABLE task (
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
);

CREATE INDEX idx_task_user ON task (user_id);
CREATE INDEX idx_task_todo ON task (todo_id);
```

---

## Error States

| Error | Cause | Response |
|-------|-------|----------|
| UserNotFound | JWT user_id doesn't exist | `{"error": "User not found"}` |
| TaskNotFound | Task ID doesn't exist | `{"error": "Task not found"}` |
| Unauthorized | Task belongs to different user | `{"error": "Unauthorized"}` |
| InvalidStatus | Status not in enum | `{"error": "Invalid status value"}` |
| InvalidPriority | Priority not in enum | `{"error": "Invalid priority value"}` |
| MissingTitle | Title field empty | `{"error": "Title is required"}` |
| DatabaseError | DB constraint violation | `{"error": "Database error"}` |

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-02-23 | Initial model based on existing Task schema |
