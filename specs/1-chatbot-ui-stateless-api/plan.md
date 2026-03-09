# Implementation Plan: Chatbot UI & Stateless Chat API Foundation

## Technical Context

- **Frontend Framework**: Next.js 14 with TypeScript, Tailwind CSS
- **Backend Framework**: FastAPI with Python 3.9+, SQLModel for database operations
- **Database**: PostgreSQL (Neon-ready)
- **Authentication**: JWT-based using Better Auth
- **UI Components**: Radix UI Primitives, Lucide React icons
- **AI Integration**: OpenAI API for chat responses
- **State Management**: Database-driven (stateless backend)
- **Current Project Status**: Existing todo application with auth system
- **Unknowns**: 
  - Specific OpenAI API integration details (NEEDS CLARIFICATION)
  - Rate limiting strategy for AI API calls (NEEDS CLARIFICATION)
  - ChatKit integration specifics (NEEDS CLARIFICATION)

## Constitution Check

- **Library-First**: The chat functionality will be built as a modular component that can be integrated into the existing application
- **CLI Interface**: Not applicable for UI components, but backend endpoints will follow API-first design
- **Test-First (NON-NEGOTIABLE)**: All new functionality will follow TDD approach with unit and integration tests
- **Integration Testing**: Focus on testing the integration between frontend, backend, and AI service
- **Observability**: Proper logging for debugging and monitoring of chat interactions
- **Versioning & Breaking Changes**: Follow semantic versioning for API endpoints
- **Simplicity**: Start with minimal viable implementation, add complexity gradually

## Gates

- ✅ **Architecture**: Stateless design aligns with project requirements
- ✅ **Security**: JWT authentication will be enforced on all chat endpoints
- ✅ **Performance**: Database queries will be optimized to prevent bottlenecks
- ⚠️ **Unknowns**: Need to resolve OpenAI API integration details before implementation
- ⚠️ **Dependencies**: Need to verify compatibility of OpenAI SDK with existing stack
- ✅ **Testing**: Unit and integration tests will be written for all new functionality

## Phase 0: Research & Discovery

### Research Tasks

#### 1. OpenAI API Integration
- **Decision**: Use OpenAI's official Python SDK for backend integration
- **Rationale**: Official SDK provides better reliability, updates, and support
- **Alternatives considered**: Direct HTTP requests, third-party wrappers

#### 2. Frontend Chat UI Component
- **Decision**: Use OpenAI ChatKit or implement custom solution with Radix UI
- **Rationale**: Custom solution offers better integration with existing design system
- **Alternatives considered**: Third-party chat components, ChatKit

#### 3. Rate Limiting Strategy
- **Decision**: Implement database-based rate limiting per user
- **Rationale**: Ensures fairness and prevents abuse while maintaining statelessness
- **Alternatives considered**: In-memory cache, external service

## Phase 1: Data Model & API Design

### Data Model: data-model.md

#### Conversation Entity
- `id` (UUID): Unique identifier for the conversation
- `user_id` (UUID): Reference to the user who owns the conversation
- `created_at` (DateTime): Timestamp when conversation was created
- `updated_at` (DateTime): Timestamp when conversation was last updated
- `title` (String, optional): Auto-generated title based on first message

#### Message Entity
- `id` (UUID): Unique identifier for the message
- `conversation_id` (UUID): Reference to the parent conversation
- `user_id` (UUID): Reference to the user who sent the message
- `role` (String): Either "user" or "assistant"
- `content` (Text): The actual message content
- `timestamp` (DateTime): When the message was created

### API Contracts

#### POST /api/{user_id}/chat
- **Description**: Send a message to the AI assistant and receive a response
- **Auth**: JWT required, user_id in token must match path parameter
- **Request Body**:
  ```json
  {
    "message": "string",
    "conversation_id": "optional UUID"
  }
  ```
- **Response**:
  ```json
  {
    "conversation_id": "UUID",
    "response": "string",
    "messages": [
      {
        "id": "UUID",
        "role": "user|assistant",
        "content": "string",
        "timestamp": "ISO 8601 datetime"
      }
    ]
  }
  ```
- **Errors**:
  - 401: Unauthorized (invalid/expired JWT)
  - 403: Forbidden (user_id mismatch)
  - 429: Too Many Requests (rate limit exceeded)
  - 500: Internal Server Error (AI service unavailable)

### Quickstart Guide

1. Ensure the database is initialized with Conversation and Message tables
2. Set up OpenAI API key in environment variables
3. Verify JWT authentication middleware is working
4. Test the chat endpoint with a sample request
5. Integrate the frontend chat component

## Phase 1: Agent Context Update

Run the following command to update agent context:
```bash
.specify/scripts/powershell/update-agent-context.ps1 -AgentType qwen
```

## Phase 2: Implementation Plan

### Backend Implementation
1. Create Conversation and Message models in SQLModel
2. Implement database operations for CRUD on conversations and messages
3. Create the chat API endpoint with JWT validation
4. Integrate OpenAI API for generating responses
5. Implement rate limiting logic
6. Add comprehensive logging and error handling

### Frontend Implementation
1. Create a chat UI component using Radix UI primitives
2. Implement message display with user/assistant differentiation
3. Add loading states during AI response generation
4. Implement error handling and retry functionality
5. Connect to the backend chat API
6. Ensure responsive design across device sizes

### Testing Strategy
1. Unit tests for backend API endpoints
2. Integration tests for database operations
3. Mock tests for OpenAI API calls
4. End-to-end tests for complete chat flow
5. Security tests for authentication enforcement

## Re-evaluated Constitution Check Post-Design

- ✅ **Modular Design**: Chat functionality is designed as a separate module that integrates with existing architecture
- ✅ **Test-First**: Comprehensive testing strategy defined with unit, integration, and end-to-end tests
- ✅ **Security**: Strong JWT-based authentication and authorization implemented with user verification
- ✅ **Observability**: Proper logging and monitoring considerations included for debugging and performance tracking
- ✅ **Simplicity**: Minimal viable implementation approach maintained focusing on core functionality first
- ✅ **Statelessness**: Backend maintains no session state between requests, relying on database for context
- ✅ **API-First**: Well-defined API contracts created for frontend-backend communication
- ✅ **Database Integrity**: Proper foreign key relationships and validation rules defined for data consistency