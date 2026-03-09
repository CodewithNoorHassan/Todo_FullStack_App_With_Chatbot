# Tasks: Chatbot UI & Stateless Chat API Foundation

## Feature Overview

**Feature**: Chatbot UI & Stateless Chat API Foundation
**Branch**: 1-chatbot-ui-stateless-api
**Priority Order**: US1 (P1) → US2 (P2) → US3 (P3)

## Dependencies

- User Story 2 (Resume Conversations) depends on User Story 1 (Chat with AI) foundational elements
- User Story 3 (Secure Access) is foundational and applies to all other stories
- Database models must be created before API endpoints

## Parallel Execution Opportunities

- Backend API development can run parallel to Frontend UI development once contracts are defined
- Database model creation can run parallel to authentication setup
- Multiple UI components can be developed in parallel after core structure is established

## Implementation Strategy

- **MVP Scope**: User Story 1 (Chat with AI Assistant) with basic functionality
- **Incremental Delivery**: Each user story builds upon the previous with additional capabilities
- **Test Early**: Authentication and security aspects tested from the beginning

---

## Phase 1: Setup

- [X] T001 Install OpenAI Python SDK in backend requirements.txt
- [X] T002 Add new database migration files for conversations and messages tables
- [X] T003 Create chat service directory structure in backend
- [X] T004 Set up chat components directory structure in frontend

## Phase 2: Foundational

- [X] T005 [P] Create Conversation SQLModel in backend/models/conversation.py
- [X] T006 [P] Create Message SQLModel in backend/models/message.py
- [X] T007 [P] Create ChatService class in backend/services/chat_service.py
- [X] T008 [P] Create JWT validation utility in backend/auth/jwt_utils.py
- [X] T009 [P] Create database repository classes for conversations/messages in backend/database/repositories/

## Phase 3: User Story 1 - Chat with AI Assistant (Priority: P1)

### Story Goal
As an authenticated user, I want to be able to send messages to an AI assistant and receive intelligent responses in a chat interface, so that I can get help with my tasks and queries.

### Independent Test
Can be fully tested by sending a message to the chat endpoint and verifying that an appropriate AI response is returned and displayed in the UI.

### Implementation Tasks

- [X] T010 [US1] Create POST /api/{user_id}/chat endpoint in backend/routers/chat.py
- [X] T011 [US1] Implement JWT token extraction and validation in chat endpoint
- [X] T012 [US1] Validate token user matches route user_id in chat endpoint
- [X] T013 [US1] Implement request payload validation for message and conversation_id
- [X] T014 [US1] Create new Conversation record if conversation_id not provided
- [X] T015 [US1] Fetch conversation message history from database (ordered)
- [X] T016 [US1] Persist user message to database in Message table
- [X] T017 [US1] Build message array from DB history for AI processing
- [X] T018 [US1] Integrate OpenAI API to generate assistant response
- [X] T019 [US1] Persist assistant message to database in Message table
- [X] T020 [US1] Return conversation_id and assistant response in endpoint response
- [X] T021 [US1] Create ChatContainer component in frontend/components/chat/ChatContainer.tsx
- [X] T022 [US1] Implement message display with chronological rendering
- [X] T023 [US1] Distinguish user vs assistant messages visually
- [X] T024 [US1] Implement message submission to chat API
- [X] T025 [US1] Add JWT passing in Authorization header for chat requests
- [X] T026 [US1] Show loading indicator during AI response generation
- [X] T027 [US1] Add retry functionality for failed requests

## Phase 4: User Story 2 - Resume Previous Conversations (Priority: P2)

### Story Goal
As an authenticated user, I want to be able to resume my previous conversations with the AI assistant, so that I can continue where I left off without losing context.

### Independent Test
Can be tested by creating a conversation, disconnecting, and then resuming the conversation to see previous messages.

### Implementation Tasks

- [X] T028 [US2] Create GET /api/{user_id}/conversations endpoint
- [X] T029 [US2] Implement pagination for conversations list endpoint
- [X] T030 [US2] Create GET /api/{user_id}/conversations/{conversation_id} endpoint
- [X] T031 [US2] Return conversation details and message history in conversation endpoint
- [X] T032 [US2] Implement conversation selection UI in frontend
- [X] T033 [US2] Load conversation history when conversation is selected
- [X] T034 [US2] Verify stateless operation by testing server restart scenario

## Phase 5: User Story 3 - Secure Access to Chat Service (Priority: P3)

### Story Goal
As a security-conscious user, I want my chat sessions to be protected by authentication, so that only I can access my conversations and my data remains private.

### Independent Test
Can be tested by attempting to access chat endpoints without proper authentication and verifying rejection occurs.

### Implementation Tasks

- [X] T035 [US3] Implement comprehensive JWT validation middleware for all chat endpoints
- [X] T036 [US3] Add user ownership validation for conversations and messages
- [X] T037 [US3] Return HTTP 401 for unauthorized requests to chat endpoints
- [X] T038 [US3] Verify user ID in route matches user ID in JWT token
- [X] T039 [US3] Add rate limiting per user to prevent abuse
- [X] T040 [US3] Implement proper error messages for authentication failures

## Phase 6: Polish & Cross-Cutting Concerns

- [X] T041 Add comprehensive logging for chat interactions in backend/logging/chat_logger.py
- [X] T042 Implement error boundary for chat components in frontend
- [X] T043 Add unit tests for chat service and repository classes
- [X] T044 Add integration tests for chat API endpoints
- [X] T045 Create end-to-end tests for complete chat flow
- [X] T046 Optimize database queries with proper indexing for chat functionality
- [X] T047 Add environment variable validation for OpenAI API key
- [X] T048 Update documentation for chat API endpoint