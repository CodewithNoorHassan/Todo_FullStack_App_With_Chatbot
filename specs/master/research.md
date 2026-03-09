# Phase 0 Research: MCP Task Tools Integration

**Date**: 2026-02-23 | **Feature**: MCP Task Tools for AI Chatbot

---

## Research Questions & Findings

### 1. MCP SDK Python Implementation

**Question**: How to implement an MCP server using the official Python SDK?

**Decision**: Use the official `mcp` Python package from PyPI

**Rationale**: 
- Official implementation maintained by Anthropic
- Full compliance with MCP specification
- Built-in support for tool definitions, validation, and error handling
- Active community and documentation

**Alternatives Considered**:
- Custom HTTP-based tool server: Rejected due to lack of standardization
- Other MCP implementations: Official SDK provides best support and updates

**Setup**:
```bash
pip install mcp
```

**Basic Server Structure**:
```python
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

server = Server("taskmaster-mcp")

@server.list_tools()
async def list_tools():
    return [
        Tool(
            name="add_task",
            description="Create a new task",
            inputSchema={
                "type": "object",
                "properties": {
                    "title": {"type": "string"},
                    "description": {"type": "string"},
                    "status": {"type": "string", "enum": ["TODO", "IN_PROGRESS", "COMPLETED", "BLOCKED"]},
                    "priority": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH", "URGENT"]}
                },
                "required": ["title"]
            }
        )
    ]

@server.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "add_task":
        # Implementation here
        return [TextContent(type="text", text="Task created")]

async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream)
```

---

### 2. OpenAI Agents SDK Integration with MCP

**Question**: How to connect OpenAI Agents SDK to MCP servers?

**Decision**: Use MCP client library to expose MCP tools to OpenAI Agents

**Rationale**:
- Clean separation between reasoning (Agent) and execution (MCP)
- Tools appear as native functions to the agent
- Automatic tool description and parameter validation
- Supports handoffs and multi-agent workflows

**Integration Pattern**:
```python
from agents import Agent, Runner
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Configure MCP server parameters
server_params = StdioServerParameters(
    command="python",
    args=["backend/mcp_server/server.py"],
    env={"DATABASE_URL": "...", "SECRET_KEY": "..."}
)

# Create MCP client session
async with stdio_client(server_params) as (read, write):
    async with ClientSession(read, write) as session:
        # Initialize MCP connection
        await session.initialize()
        
        # List available tools
        tools_response = await session.list_tools()
        
        # Create agent with MCP tools
        agent = Agent(
            name="TaskMasterAgent",
            instructions="Help users manage their tasks",
            tools=[
                # MCP tools will be exposed here
                *tools_response.tools,
                # Can also add OpenAI built-in tools
                "web_search"
            ]
        )
        
        # Run agent
        result = await Runner.run(agent, "Create a task to review the project")
```

**Key Integration Points**:
1. MCP server runs as separate process (stdio transport)
2. Agent SDK connects via MCP client
3. Tools are automatically discovered and exposed
4. Tool calls are routed through MCP protocol

---

### 3. Authentication & User Context in MCP

**Question**: How to pass user authentication context to MCP tools?

**Decision**: Pass JWT token as tool argument, validate in MCP layer

**Rationale**:
- Stateless authentication (no session management in MCP)
- Reuses existing JWT infrastructure
- Each tool call independently authenticated
- Compatible with stdio and SSE transports

**Implementation Pattern**:
```python
@server.call_tool()
async def call_tool(name: str, arguments: dict):
    # Extract JWT from arguments
    jwt_token = arguments.get("jwt_token")
    if not jwt_token:
        raise ValueError("Authentication required")
    
    # Validate JWT and extract user_id
    user_data = validate_jwt(jwt_token)
    user_id = user_data["user_id"]
    
    # Pass user_id to tool implementation
    if name == "add_task":
        task = await create_task(
            user_id=user_id,
            title=arguments["title"],
            description=arguments.get("description")
        )
        return [TextContent(type="text", text=f"Task {task.id} created")]
```

**JWT Validation** (reusing existing auth module):
```python
from auth.jwt_handler import verify_access_token

def validate_jwt(token: str) -> dict:
    payload = verify_access_token(token)
    return {
        "user_id": payload.sub,
        "email": payload.email
    }
```

---

### 4. Database Access from MCP Tools

**Question**: How should MCP tools access the database?

**Decision**: Use SQLModel with existing models and session management

**Rationale**:
- Reuses existing data models (Task, User)
- Consistent with current backend architecture
- Type-safe queries with SQLModel
- Connection pooling already configured

**Implementation Pattern**:
```python
from sqlmodel import Session, select
from database.engine import get_engine
from models.task import Task
from models.user import User

def get_session():
    engine = get_engine()
    with Session(engine) as session:
        yield session

async def create_task(user_id: uuid.UUID, title: str, description: str = None):
    session = get_session()
    
    # Validate user exists
    user = session.get(User, user_id)
    if not user:
        raise ValueError("User not found")
    
    # Create task
    task = Task(
        user_id=user_id,
        title=title,
        description=description,
        status=TaskStatus.TODO,
        priority=TaskPriority.MEDIUM
    )
    
    session.add(task)
    session.commit()
    session.refresh(task)
    
    return task
```

---

### 5. Tool Definition Best Practices

**Question**: What are the best practices for defining MCP tools?

**Decision**: Follow MCP specification with clear descriptions and validation

**Best Practices**:

1. **Clear Tool Names**: Use snake_case, action-oriented names
   - ✅ `add_task`, `list_tasks`, `update_task`
   - ❌ `task`, `create`, `doThing`

2. **Descriptive Documentation**: Explain purpose, side effects, and return values
   ```python
   Tool(
       name="complete_task",
       description="Mark a task as completed. Updates the task status to COMPLETED "
                   "and sets the completed_at timestamp. Returns the updated task."
   )
   ```

3. **Strict Input Validation**: Define complete JSON Schema
   ```python
   inputSchema={
       "type": "object",
       "properties": {
           "task_id": {"type": "string", "format": "uuid"},
           "jwt_token": {"type": "string"}
       },
       "required": ["task_id", "jwt_token"]
   }
   ```

4. **Consistent Error Handling**: Return structured errors
   ```python
   try:
       result = await operation()
       return [TextContent(type="text", text=json.dumps({"success": True, "data": result}))]
   except Exception as e:
       return [TextContent(type="text", text=json.dumps({"success": False, "error": str(e)}))]
   ```

5. **Idempotent Operations**: Design tools to be safely retriable where possible
   - Use UUIDs for idempotent creation
   - Document side effects clearly

---

### 6. Logging & Observability

**Question**: How to implement comprehensive logging for MCP tools?

**Decision**: Use Python logging with structured JSON output

**Implementation**:
```python
import logging
import json

logger = logging.getLogger("mcp-server")

@server.call_tool()
async def call_tool(name: str, arguments: dict):
    start_time = datetime.utcnow()
    
    logger.info(json.dumps({
        "event": "tool_call_start",
        "tool": name,
        "arguments": sanitize_args(arguments),
        "timestamp": start_time.isoformat()
    }))
    
    try:
        result = await execute_tool(name, arguments)
        duration = (datetime.utcnow() - start_time).total_seconds()
        
        logger.info(json.dumps({
            "event": "tool_call_success",
            "tool": name,
            "duration_ms": duration * 1000,
            "timestamp": datetime.utcnow().isoformat()
        }))
        
        return result
    except Exception as e:
        logger.error(json.dumps({
            "event": "tool_call_error",
            "tool": name,
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }))
        raise
```

---

## Technology Decisions Summary

| Component | Choice | Rationale |
|-----------|--------|-----------|
| MCP SDK | Official `mcp` Python package | Standard compliance, active maintenance |
| Transport | stdio | Simple, works with local processes |
| Authentication | JWT token passing | Stateless, reuses existing infrastructure |
| Database Access | SQLModel with existing models | Consistency, type safety |
| Tool Definitions | MCP specification with strict validation | Clear contracts, automatic validation |
| Logging | Structured JSON logging | Observability, debugging |
| Error Handling | Structured error responses | Consistent error handling |

---

## Implementation Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| MCP SDK learning curve | Medium | Reference official docs, start with simple tools |
| JWT validation complexity | Low | Reuse existing auth module |
| Database connection pooling | Low | Use existing engine configuration |
| Tool error handling | Medium | Implement comprehensive try/catch, structured errors |
| Testing MCP tools | Medium | Create unit tests with mocked sessions |

---

## Next Steps (Phase 1)

1. **Data Model**: Document task entity and relationships (reusing existing models)
2. **API Contracts**: Define MCP tool schemas and OpenAI integration patterns
3. **Quickstart**: Create setup guide for running MCP server with agent
4. **Agent Context**: Update agent configuration to include MCP tools
