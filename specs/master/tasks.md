# Tasks: MCP Task Tools Integration

**Input**: Design documents from `/specs/master/`
**Prerequisites**: plan.md, research.md, data-model.md, contracts/mcp-tools.md, quickstart.md

**Tests**: Included for MCP tool validation (unit + integration)

**Organization**: Tasks are organized by MCP tool (each tool is a "user story") to enable independent implementation and testing.

---

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which MCP tool this task implements (US1-US5)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: MCP server project initialization and dependencies

- [X] T001 Create MCP server directory structure: `backend/mcp_server/`
- [X] T002 [P] Install MCP SDK: `pip install mcp`
- [X] T002 [P] Install OpenAI Agents SDK: `pip install openai-agents`
- [X] T003 [P] Create MCP server entry point: `backend/mcp_server/__init__.py`
- [X] T004 [P] Create MCP configuration module: `backend/mcp_server/config.py`
- [X] T005 [P] Update `backend/requirements.txt` with new dependencies

✅ **Phase 1 Complete**: Setup infrastructure ready

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY MCP tool can be implemented

**⚠️ CRITICAL**: No MCP tool work can begin until this phase is complete

- [X] T006 [P] Create MCP server main module: `backend/mcp_server/server.py`
- [X] T007 [P] Create authentication helper: `backend/mcp_server/tools/auth.py`
- [X] T008 [P] Create database session helper: `backend/mcp_server/tools/db.py`
- [X] T009 [P] Create logging configuration: `backend/mcp_server/logging_config.py`
- [X] T010 [P] Create error response helper: `backend/mcp_server/tools/errors.py`

✅ **Phase 2 Complete**: Foundation ready - MCP tool implementation can now begin in parallel

---

## Phase 3: User Story 1 - add_task Tool (Priority: P1) 🎯 MVP

**Goal**: Implement MCP tool to create new tasks with full validation and persistence

**Independent Test**: Can create a task via MCP tool call and verify it exists in database

### Tests for User Story 1 ⚠️

> **NOTE: Write these tests FIRST, ensure they FAIL before implementation**

- [ ] T011 [P] [US1] Unit test for JWT validation in `tests/mcp/test_auth.py`
- [ ] T012 [P] [US1] Unit test for add_task tool in `tests/mcp/test_add_task.py`
  - Test successful task creation
  - Test missing title validation
  - Test invalid status/priority validation
  - Test JWT authentication failure
- [ ] T013 [P] [US1] Integration test in `tests/mcp/test_integration.py`
  - Test full add_task flow with database

### Implementation for User Story 1

- [ ] T014 [P] [US1] Create MCP tools package: `backend/mcp_server/tools/__init__.py`
- [ ] T015 [P] [US1] Import Task model and enums in `backend/mcp_server/tools/tasks.py`
  - Import Task, TaskCreate from `models.task`
  - Import TaskStatus, TaskPriority enums
  - Import User from `models.user`
- [ ] T016 [US1] Implement add_task MCP tool in `backend/mcp_server/tools/tasks.py`
  - Define tool schema with input validation
  - Extract and validate jwt_token
  - Extract title, description, status, priority, due_date, todo_id
  - Validate title is present (1-255 chars)
  - Validate status enum if provided
  - Validate priority enum if provided
  - Create Task instance with user_id from JWT
  - Persist to database via SQLModel Session
  - Return structured JSON response with task data
- [ ] T017 [US1] Add error handling for add_task
  - Catch missing user → AuthenticationError
  - Catch invalid enums → ValidationError
  - Catch DB errors → DatabaseError
- [ ] T018 [US1] Add structured logging for add_task tool calls
- [ ] T019 [US1] Register add_task in MCP server tool list

**Checkpoint**: At this point, add_task tool should be fully functional and testable independently

---

## Phase 4: User Story 2 - list_tasks Tool (Priority: P2)

**Goal**: Implement MCP tool to retrieve tasks with filtering, sorting, and pagination

**Independent Test**: Can retrieve user's tasks via MCP tool call with various filters

### Tests for User Story 2 ⚠️

- [ ] T020 [P] [US2] Unit test for list_tasks tool in `tests/mcp/test_list_tasks.py`
  - Test retrieving all tasks
  - Test filtering by status
  - Test filtering by priority
  - Test search functionality
  - Test pagination (skip/limit)
  - Test sorting
- [ ] T021 [P] [US2] Integration test in `tests/mcp/test_integration.py`
  - Test list_tasks with existing database records

### Implementation for User Story 2

- [ ] T022 [P] [US2] Import TaskFilterParams in `backend/mcp_server/tools/tasks.py`
- [ ] T023 [US2] Implement list_tasks MCP tool in `backend/mcp_server/tools/tasks.py`
  - Define tool schema with optional filters
  - Extract jwt_token and validate
  - Extract optional filters: status, priority, search, todo_id, skip, limit, sort_by, sort_order
  - Build SQLModel query with WHERE clauses for filters
  - Apply ORDER BY for sorting
  - Apply OFFSET/LIMIT for pagination
  - Execute query and return task list
  - Return structured JSON with tasks, total, skip, limit
- [ ] T024 [US2] Add error handling for list_tasks
  - Catch missing user → AuthenticationError
  - Catch invalid filter values → ValidationError
  - Catch DB errors → DatabaseError
- [ ] T025 [US2] Add structured logging for list_tasks tool calls
- [ ] T026 [US2] Register list_tasks in MCP server tool list

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - update_task Tool (Priority: P3)

**Goal**: Implement MCP tool to update existing task properties with ownership validation

**Independent Test**: Can update a task's properties via MCP tool call and verify changes in database

### Tests for User Story 3 ⚠️

- [ ] T027 [P] [US3] Unit test for update_task tool in `tests/mcp/test_update_task.py`
  - Test successful update
  - Test partial update (only title)
  - Test status change
  - Test task not found
  - Test unauthorized access (different user's task)
- [ ] T028 [P] [US3] Integration test in `tests/mcp/test_integration.py`
  - Test full update flow with database

### Implementation for User Story 3

- [ ] T029 [P] [US3] Import TaskUpdate schema in `backend/mcp_server/tools/tasks.py`
- [ ] T030 [US3] Implement update_task MCP tool in `backend/mcp_server/tools/tasks.py`
  - Define tool schema with task_id and optional update fields
  - Extract jwt_token and validate
  - Extract task_id (required)
  - Extract optional updates: title, description, status, priority, due_date
  - Fetch task from database by task_id
  - Verify task exists → NotFoundError if not
  - Verify task.user_id == authenticated user_id → UnauthorizedError if not
  - Update only provided fields (partial update support)
  - Validate updated_at timestamp
  - Commit changes to database
  - Return updated task as structured JSON
- [ ] T031 [US3] Add error handling for update_task
  - Task not found → NotFoundError
  - Unauthorized access → UnauthorizedError
  - Invalid field values → ValidationError
  - DB errors → DatabaseError
- [ ] T032 [US3] Add structured logging for update_task tool calls
- [ ] T033 [US3] Register update_task in MCP server tool list

**Checkpoint**: At this point, User Stories 1, 2, AND 3 should all work independently

---

## Phase 6: User Story 4 - complete_task Tool (Priority: P4)

**Goal**: Implement MCP tool to mark tasks as completed with timestamp

**Independent Test**: Can complete a task via MCP tool call and verify status + completed_at timestamp

### Tests for User Story 4 ⚠️

- [ ] T034 [P] [US4] Unit test for complete_task tool in `tests/mcp/test_complete_task.py`
  - Test successful completion
  - Test task not found
  - Test unauthorized access
  - Test already completed task
- [ ] T035 [P] [US4] Integration test in `tests/mcp/test_integration.py`
  - Test full completion flow with database

### Implementation for User Story 4

- [ ] T036 [US4] Implement complete_task MCP tool in `backend/mcp_server/tools/tasks.py`
  - Define tool schema with task_id (required) and jwt_token
  - Extract jwt_token and validate
  - Extract task_id (required)
  - Fetch task from database by task_id
  - Verify task exists → NotFoundError if not
  - Verify task.user_id == authenticated user_id → UnauthorizedError if not
  - Set task.status = TaskStatus.COMPLETED
  - Set task.completed = True
  - Set task.completed_at = current UTC datetime
  - Commit changes to database
  - Return updated task as structured JSON
- [ ] T037 [US4] Add error handling for complete_task
  - Task not found → NotFoundError
  - Unauthorized access → UnauthorizedError
  - DB errors → DatabaseError
- [ ] T038 [US4] Add structured logging for complete_task tool calls
- [ ] T039 [US4] Register complete_task in MCP server tool list

**Checkpoint**: At this point, User Stories 1-4 should all work independently

---

## Phase 7: User Story 5 - delete_task Tool (Priority: P5)

**Goal**: Implement MCP tool to permanently delete tasks with ownership validation

**Independent Test**: Can delete a task via MCP tool call and verify it's removed from database

### Tests for User Story 5 ⚠️

- [ ] T040 [P] [US5] Unit test for delete_task tool in `tests/mcp/test_delete_task.py`
  - Test successful deletion
  - Test task not found
  - Test unauthorized access
  - Test deletion confirmation response
- [ ] T041 [P] [US5] Integration test in `tests/mcp/test_integration.py`
  - Test full deletion flow with database

### Implementation for User Story 5

- [ ] T042 [US5] Implement delete_task MCP tool in `backend/mcp_server/tools/tasks.py`
  - Define tool schema with task_id (required) and jwt_token
  - Extract jwt_token and validate
  - Extract task_id (required)
  - Fetch task from database by task_id
  - Verify task exists → NotFoundError if not
  - Verify task.user_id == authenticated user_id → UnauthorizedError if not
  - Delete task from database using Session.delete()
  - Commit deletion
  - Return structured JSON with success message and deleted_task_id
- [ ] T043 [US5] Add error handling for delete_task
  - Task not found → NotFoundError
  - Unauthorized access → UnauthorizedError
  - DB errors → DatabaseError
- [ ] T044 [US5] Add structured logging for delete_task tool calls
- [ ] T045 [US5] Register delete_task in MCP server tool list

**Checkpoint**: All 5 MCP tools should now be independently functional

---

## Phase 8: OpenAI Agents SDK Integration (Priority: P1) 🎯 CRITICAL

**Goal**: Integrate MCP server with OpenAI Agents SDK so chatbot can call MCP tools

**Independent Test**: Chatbot message triggers MCP tool call and task is created/updated

### Implementation for Phase 8

- [X] T047 [P] Create MCP client wrapper: `backend/app/mcp_client.py`
- [X] T048 [P] Update chat router: `backend/routers/chat.py`
- [X] T049 [P] Create OpenAI Agent configuration: Integrated in mcp_client.py
- [X] T050 Update chat endpoint to use agent + MCP
- [X] T051 Add error handling for agent-MCP integration

✅ **Phase 8 Complete**: Chatbot can now call MCP tools to manage tasks

---

## Phase 9: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple MCP tools

- [ ] T052 [P] Update quickstart.md with MCP server setup instructions
- [ ] T053 [P] Add MCP server documentation to `backend/API_DOCUMENTATION.md`
- [ ] T054 [P] Create MCP server startup script: `backend/scripts/start_mcp_server.py`
- [ ] T055 [P] Add environment variable validation in `backend/mcp_server/config.py`
- [ ] T056 [P] Performance optimization: Add database connection pooling for MCP tools
- [ ] T057 [P] Security hardening: Add rate limiting for MCP tool calls
- [ ] T058 [P] Run quickstart.md validation tests
- [ ] T059 [P] Verify constitution compliance (all 10 principles)
- [ ] T060 [P] Final integration test: Full chatbot flow with all 5 tools

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - **BLOCKS all MCP tools**
- **MCP Tools (Phase 3-7)**: All depend on Foundational phase completion
  - Tools can then proceed in parallel (if staffed)
  - Or sequentially in priority order (add_task → list_tasks → update_task → complete_task → delete_task)
- **Agent Integration (Phase 8)**: Depends on at least add_task (US1) completion
- **Polish (Phase 9)**: Depends on all MCP tools and agent integration being complete

### MCP Tool Dependencies

- **add_task (US1)**: Can start after Foundational (Phase 2) - No dependencies on other tools
- **list_tasks (US2)**: Can start after Foundational (Phase 2) - Independent
- **update_task (US3)**: Can start after Foundational (Phase 2) - Independent
- **complete_task (US4)**: Can start after Foundational (Phase 2) - Independent
- **delete_task (US5)**: Can start after Foundational (Phase 2) - Independent

### Within Each MCP Tool

1. Tests (if included) MUST be written and FAIL before implementation
2. Import models and dependencies
3. Implement tool logic with validation
4. Add error handling
5. Add logging
6. Register tool in MCP server

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all 5 MCP tools can start in parallel (if team capacity allows)
- All tests for a tool marked [P] can run in parallel
- Agent integration (Phase 8) can start once add_task (US1) is complete

---

## Parallel Example: MCP Tools

```bash
# Once Foundational phase completes, launch all 5 tools in parallel:
# Developer A: add_task (T014-T019)
# Developer B: list_tasks (T022-T026)
# Developer C: update_task (T029-T033)
# Developer D: complete_task (T036-T039)
# Developer E: delete_task (T042-T045)

# Launch all tests for a tool together:
# Task: "Unit test for add_task tool in tests/mcp/test_add_task.py"
# Task: "Integration test in tests/mcp/test_integration.py"
```

---

## Implementation Strategy

### MVP First (add_task + Agent Integration)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all tools)
3. Complete Phase 3: add_task (US1)
4. Complete Phase 8: Agent Integration (minimum: add_task only)
5. **STOP and VALIDATE**: Test "Create a task" via chatbot
6. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add add_task (US1) → Test independently
3. Add Agent Integration for add_task → Test via chatbot → Deploy/Demo (MVP!)
4. Add list_tasks (US2) → Test independently → Test via chatbot → Deploy/Demo
5. Add update_task (US3) → Test independently → Test via chatbot → Deploy/Demo
6. Add complete_task (US4) → Test independently → Test via chatbot → Deploy/Demo
7. Add delete_task (US5) → Test independently → Test via chatbot → Deploy/Demo
8. Each tool adds value without breaking previous tools

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: add_task (US1)
   - Developer B: list_tasks (US2)
   - Developer C: update_task (US3)
   - Developer D: complete_task (US4)
   - Developer E: delete_task (US5)
3. All tools complete and register independently
4. One developer integrates with Agent (Phase 8)
5. Polish phase (Phase 9) as team capacity allows

---

## Task Summary

| Phase | Description | Task Count |
|-------|-------------|------------|
| Phase 1 | Setup | 5 tasks |
| Phase 2 | Foundational | 5 tasks |
| Phase 3 | add_task (US1) | 8 tasks (6 impl + 2 tests) |
| Phase 4 | list_tasks (US2) | 7 tasks (5 impl + 2 tests) |
| Phase 5 | update_task (US3) | 7 tasks (5 impl + 2 tests) |
| Phase 6 | complete_task (US4) | 6 tasks (4 impl + 2 tests) |
| Phase 7 | delete_task (US5) | 6 tasks (4 impl + 2 tests) |
| Phase 8 | Agent Integration | 6 tasks |
| Phase 9 | Polish | 9 tasks |
| **Total** | **All Phases** | **59 tasks** |

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific MCP tool (US1-US5) for traceability
- Each MCP tool should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate tool independently
- **Constitution Compliance**: All tasks must follow MCP Exclusivity Rule (no direct DB access from agent)
