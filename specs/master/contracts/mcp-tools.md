# MCP Tool Contracts

**Date**: 2026-02-23 | **Feature**: MCP Task Tools

---

## Overview

This document defines the MCP tool contracts for task operations. Each tool follows the MCP specification with strict input validation and structured outputs.

---

## Tool: add_task

### Purpose

Create a new task for the authenticated user.

### Input Schema

```json
{
  "name": "add_task",
  "description": "Create a new task for the authenticated user. Returns the created task with ID.",
  "inputSchema": {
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
}
```

### Output Schema

```json
{
  "type": "object",
  "properties": {
    "success": {"type": "boolean"},
    "data": {
      "type": "object",
      "properties": {
        "id": {"type": "string", "format": "uuid"},
        "user_id": {"type": "string", "format": "uuid"},
        "title": {"type": "string"},
        "description": {"type": "string"},
        "status": {"type": "string"},
        "priority": {"type": "string"},
        "due_date": {"type": "string", "format": "date-time"},
        "completed": {"type": "boolean"},
        "completed_at": {"type": "string", "format": "date-time"},
        "created_at": {"type": "string", "format": "date-time"},
        "updated_at": {"type": "string", "format": "date-time"}
      }
    },
    "error": {"type": "string"}
  }
}
```

### Example Call

```python
result = await session.call_tool("add_task", {
    "jwt_token": "eyJhbGciOiJIUzI1NiIs...",
    "title": "Review project documentation",
    "description": "Go through all markdown files and update outdated information",
    "priority": "HIGH",
    "due_date": "2026-02-28T23:59:59Z"
})
```

### Example Response

```json
{
  "success": true,
  "data": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "user_id": "123e4567-e89b-12d3-a456-426614174000",
    "title": "Review project documentation",
    "description": "Go through all markdown files and update outdated information",
    "status": "TODO",
    "priority": "HIGH",
    "due_date": "2026-02-28T23:59:59Z",
    "completed": false,
    "completed_at": null,
    "created_at": "2026-02-23T13:30:00Z",
    "updated_at": "2026-02-23T13:30:00Z"
  }
}
```

---

## Tool: list_tasks

### Purpose

Retrieve a list of tasks for the authenticated user with optional filtering.

### Input Schema

```json
{
  "name": "list_tasks",
  "description": "List tasks for the authenticated user with optional filtering and pagination.",
  "inputSchema": {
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
}
```

### Output Schema

```json
{
  "type": "object",
  "properties": {
    "success": {"type": "boolean"},
    "data": {
      "type": "object",
      "properties": {
        "tasks": {
          "type": "array",
          "items": {"$ref": "#/definitions/Task"}
        },
        "total": {"type": "integer"},
        "skip": {"type": "integer"},
        "limit": {"type": "integer"}
      }
    },
    "error": {"type": "string"}
  }
}
```

### Example Call

```python
result = await session.call_tool("list_tasks", {
    "jwt_token": "eyJhbGciOiJIUzI1NiIs...",
    "status": ["TODO", "IN_PROGRESS"],
    "priority": ["HIGH", "URGENT"],
    "search": "documentation",
    "limit": 10,
    "sort_by": "due_date",
    "sort_order": "asc"
})
```

### Example Response

```json
{
  "success": true,
  "data": {
    "tasks": [
      {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "title": "Review project documentation",
        "status": "TODO",
        "priority": "HIGH",
        "due_date": "2026-02-28T23:59:59Z"
      }
    ],
    "total": 1,
    "skip": 0,
    "limit": 10
  }
}
```

---

## Tool: update_task

### Purpose

Update an existing task's properties.

### Input Schema

```json
{
  "name": "update_task",
  "description": "Update an existing task. Only provided fields will be updated.",
  "inputSchema": {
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
}
```

### Output Schema

```json
{
  "type": "object",
  "properties": {
    "success": {"type": "boolean"},
    "data": {
      "type": "object",
      "properties": {
        "id": {"type": "string", "format": "uuid"},
        "user_id": {"type": "string", "format": "uuid"},
        "title": {"type": "string"},
        "description": {"type": "string"},
        "status": {"type": "string"},
        "priority": {"type": "string"},
        "due_date": {"type": "string", "format": "date-time"},
        "completed": {"type": "boolean"},
        "completed_at": {"type": "string", "format": "date-time"},
        "created_at": {"type": "string", "format": "date-time"},
        "updated_at": {"type": "string", "format": "date-time"}
      }
    },
    "error": {"type": "string"}
  }
}
```

### Example Call

```python
result = await session.call_tool("update_task", {
    "jwt_token": "eyJhbGciOiJIUzI1NiIs...",
    "task_id": "550e8400-e29b-41d4-a716-446655440000",
    "status": "IN_PROGRESS",
    "priority": "URGENT"
})
```

---

## Tool: complete_task

### Purpose

Mark a task as completed.

### Input Schema

```json
{
  "name": "complete_task",
  "description": "Mark a task as completed. Sets status to COMPLETED and records completion timestamp.",
  "inputSchema": {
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
}
```

### Output Schema

```json
{
  "type": "object",
  "properties": {
    "success": {"type": "boolean"},
    "data": {
      "type": "object",
      "properties": {
        "id": {"type": "string", "format": "uuid"},
        "status": {"type": "string"},
        "completed": {"type": "boolean"},
        "completed_at": {"type": "string", "format": "date-time"},
        "updated_at": {"type": "string", "format": "date-time"}
      }
    },
    "error": {"type": "string"}
  }
}
```

### Example Call

```python
result = await session.call_tool("complete_task", {
    "jwt_token": "eyJhbGciOiJIUzI1NiIs...",
    "task_id": "550e8400-e29b-41d4-a716-446655440000"
})
```

---

## Tool: delete_task

### Purpose

Delete a task permanently.

### Input Schema

```json
{
  "name": "delete_task",
  "description": "Permanently delete a task. This action cannot be undone.",
  "inputSchema": {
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
}
```

### Output Schema

```json
{
  "type": "object",
  "properties": {
    "success": {"type": "boolean"},
    "data": {
      "type": "object",
      "properties": {
        "message": {"type": "string"},
        "deleted_task_id": {"type": "string", "format": "uuid"}
      }
    },
    "error": {"type": "string"}
  }
}
```

### Example Call

```python
result = await session.call_tool("delete_task", {
    "jwt_token": "eyJhbGciOiJIUzI1NiIs...",
    "task_id": "550e8400-e29b-41d4-a716-446655440000"
})
```

---

## Error Responses

### Common Error Codes

| Error | HTTP Equivalent | Description |
|-------|-----------------|-------------|
| `AuthenticationError` | 401 | Invalid or missing JWT token |
| `UnauthorizedError` | 403 | Task belongs to different user |
| `NotFoundError` | 404 | Task not found |
| `ValidationError` | 400 | Invalid input parameters |
| `DatabaseError` | 500 | Database operation failed |

### Error Response Format

```json
{
  "success": false,
  "error": "ErrorType: Error message",
  "details": {
    "code": "NOT_FOUND",
    "field": "task_id"
  }
}
```

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2026-02-23 | Initial tool contracts |
