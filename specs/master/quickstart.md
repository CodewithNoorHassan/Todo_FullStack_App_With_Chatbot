# Quickstart: MCP Task Tools Integration

**Date**: 2026-02-23 | **Feature**: MCP Task Tools

---

## Overview

This guide walks you through setting up and running the MCP server for task management with the AI chatbot.

---

## Prerequisites

- Python 3.11 or higher
- Node.js 18+ (for frontend)
- Neon PostgreSQL database (configured)
- OpenAI API key

---

## Step 1: Install Dependencies

### Backend Dependencies

```bash
cd backend
pip install -r requirements.txt
pip install mcp openai-agents
```

### Verify Installation

```bash
python -c "import mcp; print(mcp.__version__)"
```

---

## Step 2: Configure Environment Variables

Create or update `backend/.env`:

```bash
# Database Configuration
DATABASE_URL=postgresql://user:password@host/neondb?sslmode=require

# Authentication Configuration
SECRET_KEY=your_secret_key_here
BETTER_AUTH_SECRET=your_better_auth_secret

# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key

# MCP Configuration
MCP_SERVER_NAME=taskmaster-mcp
MCP_LOG_LEVEL=info
```

---

## Step 3: Verify Database Schema

Ensure the database tables are created:

```bash
cd backend
python migrate_recreate_tables.py
```

Expected output:
```
Loading environment from ...
Recreating all tables with correct schema...
Creating conversations table...
Creating messages table...
Creating todo table...
Creating task table...
All tables recreated successfully!
Migration completed successfully!
```

---

## Step 4: Start the MCP Server

### Development Mode

```bash
cd backend
python -m mcp_server.server
```

### Production Mode (with logging)

```bash
cd backend
MCP_LOG_LEVEL=info python -m mcp_server.server
```

The MCP server uses stdio transport and will wait for connections from the agent.

---

## Step 5: Start the Backend API

In a separate terminal:

```bash
cd backend
python -m uvicorn app.main:app --reload --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete.
```

---

## Step 6: Start the Frontend

In another terminal:

```bash
cd frontend
npm run dev
```

Expected output:
```
- ready started server on 0.0.0.0:3004, url: http://localhost:3004
```

---

## Step 7: Test the Integration

### Test via Chat Interface

1. Open http://localhost:3004 in your browser
2. Register or login
3. Send a message: "Create a task to review the documentation"
4. The chatbot should call the MCP tool and create the task
5. Verify the task appears in your task list

### Test via MCP Tool Directly (Debug)

Create a test script `test_mcp.py`:

```python
import asyncio
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

async def test_mcp():
    # Configure MCP server
    server_params = StdioServerParameters(
        command="python",
        args=["backend/mcp_server/server.py"],
        env={
            "DATABASE_URL": "your_db_url",
            "SECRET_KEY": "your_secret"
        }
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize
            await session.initialize()
            
            # List tools
            tools = await session.list_tools()
            print("Available tools:", [t.name for t in tools.tools])
            
            # Call a tool
            result = await session.call_tool("add_task", {
                "jwt_token": "your_jwt_token",
                "title": "Test task",
                "description": "Testing MCP integration"
            })
            
            print("Result:", result)

if __name__ == "__main__":
    asyncio.run(test_mcp())
```

---

## Verification Checklist

- [ ] MCP server starts without errors
- [ ] Backend API responds on http://localhost:8000
- [ ] Frontend loads on http://localhost:3004
- [ ] Can register/login successfully
- [ ] Chatbot can create tasks via MCP
- [ ] Tasks appear in the task list
- [ ] Can update and complete tasks via chatbot
- [ ] Can delete tasks via chatbot

---

## Troubleshooting

### MCP Server Won't Start

**Error**: `ModuleNotFoundError: No module named 'mcp'`

**Solution**:
```bash
pip install mcp
```

### Database Connection Error

**Error**: `could not connect to server`

**Solution**:
1. Verify DATABASE_URL in `.env`
2. Check network connection to Neon
3. Test connection: `psql "$DATABASE_URL" -c "SELECT 1"`

### Authentication Error

**Error**: `Invalid token` or `Authentication required`

**Solution**:
1. Verify SECRET_KEY matches between backend and MCP server
2. Ensure JWT token is from current session
3. Check token expiration

### Tool Not Found

**Error**: `Tool 'add_task' not found`

**Solution**:
1. Verify MCP server is running
2. Check tool registration in `mcp_server/tools/tasks.py`
3. Restart MCP server

---

## Next Steps

After verifying the setup:

1. **Explore MCP Tools**: Review `contracts/mcp-tools.md` for detailed API contracts
2. **Understand Data Model**: Read `data-model.md` for task entity details
3. **Implement Custom Logic**: Extend tools in `mcp_server/tools/`
4. **Add Monitoring**: Set up logging and observability
5. **Write Tests**: Create test cases in `tests/mcp/`

---

## Architecture Reference

```
┌─────────────┐      ┌──────────────┐      ┌─────────────┐
│   Frontend  │─────▶│  Backend API │─────▶│  MCP Server │
│  (Next.js)  │◀─────│   (FastAPI)  │◀─────│  (MCP SDK)  │
└─────────────┘      └──────────────┘      └─────────────┘
                            │                     │
                            ▼                     ▼
                     ┌──────────────┐      ┌─────────────┐
                     │  OpenAI API  │      │  Database   │
                     │   (Agent)    │      │ (PostgreSQL)│
                     └──────────────┘      └─────────────┘
```

---

## Support

For issues or questions:
- Check logs in `backend/logs/`
- Review error messages carefully
- Consult documentation in `specs/master/`
- Run health check: `curl http://localhost:8000/api/health`
