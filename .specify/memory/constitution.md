<!--
Sync Impact Report:
- Version change: 1.0.0 → 1.1.0 (MINOR: Added Phase III MCP-specific principles and enforcement rules)
- Added sections: MCP Exclusivity Rule, MCP Tool Contract, Required MCP Tools, Database Authority, Error Handling Policy, Agent Interaction Rule, Compliance Rule, Judge Validation Criteria, Immutability Clause
- Modified principles: Enhanced existing MCP principles with Phase III specifics
- Templates requiring updates: None (principles are additive and reinforce existing templates)
- Follow-up TODOs: None
-->
# TaskMaster Constitution

**Phase III: MCP Layer for AI Chatbot**

---

## Core Principles

### I. Tool-Driven AI Behavior
AI agents must operate through MCP tools exclusively and never access the database directly. All data operations must be mediated by the MCP server to ensure proper security, auditability, and consistency.
- **Rationale**: Prevents unauthorized data access and ensures all operations are traceable and governed by business logic.
- **Enforcement**: Any task functionality working without MCP is invalid.

### II. MCP as Single Execution Layer
The MCP server serves as the sole execution layer for all task-related operations, providing a unified interface between AI agents and the underlying system.
- **Rationale**: Centralizes business logic, security controls, and operational concerns in one place for easier maintenance and governance.
- **Scope**: Applies to Phase III MCP layer only (frontend UI, chatbot design, UX out of scope).

### III. Stateless MCP Tools
MCP tools must be stateless and rely on database-backed state rather than in-memory storage. Each tool invocation should be independent and idempotent where possible.
- **Rationale**: Ensures system reliability, scalability, and resilience to server restarts without loss of operational context.
- **Requirements**:
  - No in-memory state
  - No cached task data
  - No reliance on previous tool calls
  - All state fetched from database per call

### IV. Separation of Reasoning and Execution
Clear separation must be maintained between AI reasoning (handled by the agent) and task execution (handled by MCP tools). The agent decides what to do, while tools handle how to do it safely.
- **Rationale**: Improves security by limiting agent capabilities and enables better audit trails of executed actions.
- **Agent Role**: Trust MCP tool results, explain errors (not generate them).

### V. Deterministic and Auditable Operations
All task operations must be deterministic, with structured outputs and comprehensive logging to ensure auditability and reproducibility.
- **Rationale**: Enables debugging, compliance, and accountability for all system operations initiated by AI agents.
- **Requirement**: Silent success or failure is prohibited.

### VI. Security-First Architecture
Security controls must be enforced at the tool level with explicit user_id passing, task ownership validation, and JWT-based authentication for all operations.
- **Rationale**: Protects user data and ensures that AI agents operate within authorized boundaries at all times.
- **Enforcement**: Each MCP tool MUST validate user ownership.

---

## MCP Exclusivity Rule (Non-Negotiable)

**All task operations MUST be executed via MCP tools.**

### Allowed Operations
- ✅ Task CRUD via MCP tools only
- ✅ Database access only inside MCP tools
- ✅ Stateless MCP tool execution
- ✅ SQLModel + Neon PostgreSQL

### Forbidden Operations
- ❌ Task creation/update/deletion outside MCP
- ❌ Direct database access from chat endpoint
- ❌ Manual or hardcoded chatbot task logic
- ❌ Agent-side task mutation logic

**Compliance Rule**: If task functionality works without MCP, the implementation is invalid. MCP usage is mandatory, not optional.

---

## MCP Tool Contract

Each MCP tool MUST adhere to the following contract:

1. **Explicit Parameters**: Accept all required parameters explicitly (no implicit context)
2. **Ownership Validation**: Validate user ownership (`user_id`) on every call
3. **Single Responsibility**: Perform exactly ONE responsibility
4. **Database Persistence**: Persist all changes to the database
5. **Structured Response**: Return structured JSON responses
6. **Error Transparency**: Detect missing or unauthorized tasks and return explicit error objects

**Prohibited**: Silent success or failure.

---

## Required MCP Tools

The MCP server MUST expose exactly the following tools (no more, no less):

| Tool | Purpose |
|------|---------|
| `add_task` | Create a new task |
| `list_tasks` | Retrieve tasks with filtering |
| `update_task` | Update existing task properties |
| `complete_task` | Mark a task as completed |
| `delete_task` | Permanently delete a task |

No additional task-management tools are permitted without constitution amendment.

---

## Database Authority

The database is the single source of truth for all task state.

**MCP Tools MUST:**
- Read current state from database before operations
- Write final state to database after operations
- Never infer or assume state from context

**Database Technology**: Neon Serverless PostgreSQL with SQLModel ORM.

---

## Error Handling Policy

MCP tools MUST implement comprehensive error handling:

1. **Detection**: Detect missing tasks, unauthorized access, invalid parameters
2. **Explicit Errors**: Return explicit error objects with error type and message
3. **No Exceptions**: Avoid raising unhandled exceptions to the agent
4. **Agent Responsibility**: The agent explains errors to users; MCP tools return structured error data

**Error Response Format:**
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

## Agent Interaction Rule

**AI Agent Constraints:**
- ✅ MAY call MCP tools when task operations are needed
- ✅ MUST NOT bypass MCP tools for any task operation
- ✅ MUST trust MCP tool results as authoritative
- ✅ MUST explain MCP errors to users (not generate them)

All task-related intelligence flows through MCP. The agent is the reasoning layer; MCP is the execution layer.

---

## Technology Stack Requirements

All components must follow the specified technology stack without deviation:

| Component | Technology | Constraint |
|-----------|------------|------------|
| MCP Server | Official MCP SDK (Python) | Mandatory |
| Backend API | Python FastAPI | Mandatory |
| AI Framework | OpenAI Agents SDK | Mandatory |
| ORM | SQLModel | Mandatory |
| Database | Neon Serverless PostgreSQL | Mandatory |
| Authentication | Better Auth (JWT) | Mandatory |

---

## Operational Requirements

| Requirement | Description |
|-------------|-------------|
| No Direct DB Access | AI agents cannot access database directly |
| Traceable Operations | All operations logged with audit trails |
| Stateless Tools | Tools restart-safe, no in-memory state |
| Graceful Errors | Error handling informative and structured |
| Security Priority | Performance must not compromise security |

---

## Judge Validation Criteria

The MCP layer implementation is considered valid **if and only if** all criteria are met:

1. ✅ Tasks are created only via MCP tools
2. ✅ Database state accurately reflects MCP tool calls
3. ✅ Server restarts do not affect task behavior (stateless verification)
4. ✅ No manual task logic exists in chat endpoint or agent code
5. ✅ All 5 required MCP tools are implemented and functional
6. ✅ Each tool validates user ownership and returns structured responses

**Failure Condition**: If any task operation succeeds without MCP involvement, the implementation is invalid.

---

## Immutability Clause

**This MCP constitution may not be modified during Phase III.**

All MCP design and implementation MUST comply with this document. Amendments require:
- Formal documentation of proposed changes
- Team approval
- Migration plan for existing code
- Constitution version increment per semantic versioning

---

## Governance

### Amendment Process
1. Propose change with rationale and impact analysis
2. Team review and approval
3. Update constitution with sync impact report
4. Increment version per semantic versioning rules
5. Migrate existing code if required

### Versioning Policy
- **MAJOR**: Backward incompatible changes (principle removals, redefinitions)
- **MINOR**: New principles, added sections, material expansions
- **PATCH**: Clarifications, wording fixes, non-semantic refinements

### Compliance Review
All pull requests and code reviews MUST verify compliance with these principles. Non-compliant code must be rejected or refactored before merging.

### Scope
This constitution applies **only** to the MCP (Model Context Protocol) layer used in Phase III of the Todo AI Chatbot.

**Out of Scope**: Frontend UI, chatbot design, user experience (covered by separate documents).

---

**Version**: 1.1.0 | **Ratified**: 2026-02-07 | **Last Amended**: 2026-02-23
