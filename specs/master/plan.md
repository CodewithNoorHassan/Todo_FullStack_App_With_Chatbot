# Implementation Plan: MCP Task Tools Integration

**Branch**: `master` | **Date**: 2026-02-23 | **Spec**: `/specs/master/spec.md`
**Input**: Enable real task management through MCP tools so the AI chatbot performs create, list, update, complete, and delete operations as defined in Hackathon Phase III.

**Note**: This template is filled in by the `/sp.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

Build an MCP server that exposes task operations (add_task, list_tasks, update_task, complete_task, delete_task) as tools for the AI chatbot. The MCP server will be the sole execution layer for task operations, maintaining separation between AI reasoning (OpenAI Agents SDK) and task execution (MCP tools). All task state will be stored in Neon PostgreSQL via SQLModel, with JWT-based authentication ensuring user ownership validation.

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: MCP SDK (official Python), FastAPI, SQLModel, OpenAI Agents SDK
**Storage**: Neon Serverless PostgreSQL (existing database)
**Testing**: pytest for unit tests, integration tests for MCP tools
**Target Platform**: Windows/Linux server (local development + deployment)
**Project Type**: Single project with backend API and MCP server components
**Performance Goals**: <200ms p95 for MCP tool calls, support 100 concurrent tool invocations
**Constraints**: MCP tools must be stateless, all operations require valid user_id, JWT authentication required
**Scale/Scope**: Single user sessions, task operations per authenticated user, chatbot-driven workflow

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Compliance Check | Status |
|-----------|------------------|--------|
| Tool-Driven AI Behavior | AI agents will use MCP tools exclusively for task operations | ✅ PASS |
| MCP as Single Execution Layer | All task logic resides in MCP tools, not in agent or chat endpoint | ✅ PASS |
| Stateless MCP Tools | Tools will be stateless, using database-backed state only | ✅ PASS |
| Separation of Reasoning and Execution | OpenAI Agents SDK handles reasoning, MCP handles execution | ✅ PASS |
| Deterministic and Auditable Operations | All tool calls logged with structured outputs | ✅ PASS |
| Security-First Architecture | JWT auth, user_id validation, task ownership checks | ✅ PASS |
| Technology Stack | MCP SDK (official), FastAPI, SQLModel, Neon PostgreSQL | ✅ PASS |
| Operational Requirements | No direct DB access from agents, stateless tools, comprehensive logging | ✅ PASS |

**GATE RESULT**: ✅ PASS - All constitution principles satisfied. Proceeding to Phase 0.

## Project Structure

### Documentation (this feature)

```text
specs/master/
├── plan.md              # This file
├── research.md          # Phase 0 output
├── data-model.md        # Phase 1 output
├── quickstart.md        # Phase 1 output
├── contracts/           # Phase 1 output
└── tasks.md             # Phase 2 output
```

### Source Code (repository root)

```text
backend/
├── mcp_server/          # NEW: MCP server implementation
│   ├── __init__.py
│   ├── server.py        # MCP server entry point
│   ├── tools/           # MCP tool definitions
│   │   ├── __init__.py
│   │   ├── tasks.py     # Task operation tools
│   │   └── auth.py      # Authentication helper
│   └── config.py        # MCP configuration
├── app/
│   └── main.py          # FastAPI application (updated to include MCP)
├── routers/
│   ├── chat.py          # Chat endpoint (updated to use MCP)
│   └── task.py          # Existing REST API (preserved)
├── models/
│   ├── task.py          # Task model (existing)
│   └── user.py          # User model (existing)
├── services/
│   └── task_service.py  # Task business logic (reused by MCP)
└── auth/
    └── jwt_handler.py   # JWT authentication (reused by MCP)

tests/
├── mcp/
│   ├── test_tools.py    # MCP tool unit tests
│   └── test_integration.py  # MCP integration tests
└── existing/            # Existing test suite (preserved)
```

**Structure Decision**: Single project structure with new `mcp_server/` directory for MCP implementation. Existing REST API preserved for backward compatibility. Chat endpoint updated to integrate with MCP server.

## Constitution Check (Post-Design)

*Re-evaluation after Phase 1 design completion*

| Principle | Design Validation | Status |
|-----------|-------------------|--------|
| Tool-Driven AI Behavior | MCP tools defined in contracts, agent uses tools exclusively | ✅ PASS |
| MCP as Single Execution Layer | All task operations in `mcp_server/tools/tasks.py`, agent has no direct DB access | ✅ PASS |
| Stateless MCP Tools | Tools use database state only, no in-memory storage | ✅ PASS |
| Separation of Reasoning and Execution | OpenAI Agents SDK for reasoning, MCP SDK for execution | ✅ PASS |
| Deterministic and Auditable Operations | Structured JSON logging, tool call tracking | ✅ PASS |
| Security-First Architecture | JWT validation in each tool, user_id ownership checks | ✅ PASS |
| Technology Stack | MCP SDK, FastAPI, SQLModel, Neon PostgreSQL preserved | ✅ PASS |
| Operational Requirements | Stateless tools, comprehensive logging, no direct agent DB access | ✅ PASS |

**GATE RESULT**: ✅ PASS - All constitution principles satisfied in design. Proceeding to implementation.

## Complexity Tracking

No constitution violations. Standard complexity tracking applies.

---

## Phase 2 Summary

**Status**: Planning complete. Ready for task implementation.

**Generated Artifacts**:
- ✅ `specs/master/plan.md` - This implementation plan
- ✅ `specs/master/research.md` - Phase 0 research findings
- ✅ `specs/master/data-model.md` - Task entity model documentation
- ✅ `specs/master/contracts/mcp-tools.md` - MCP tool API contracts
- ✅ `specs/master/quickstart.md` - Setup and usage guide
- ✅ `QWEN.md` - Updated agent context with MCP technologies

**Next Step**: Run `/sp.tasks` to generate implementation tasks.

---

## Implementation Checklist

### Phase 0: Research (Complete)
- [x] Research MCP SDK Python implementation
- [x] Research OpenAI Agents SDK integration patterns
- [x] Document authentication approach
- [x] Document database access patterns
- [x] Document tool definition best practices

### Phase 1: Design (Complete)
- [x] Document data model
- [x] Define MCP tool contracts
- [x] Create quickstart guide
- [x] Update agent context
- [x] Re-validate constitution compliance

### Phase 2: Tasks (Pending)
- [ ] Generate implementation tasks
- [ ] Create MCP server structure
- [ ] Implement task tools
- [ ] Integrate with OpenAI Agents SDK
- [ ] Write tests
- [ ] Document and deploy
