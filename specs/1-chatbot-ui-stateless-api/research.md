# Research Findings: Chatbot UI & Stateless Chat API Foundation

## 1. OpenAI API Integration

### Decision
Use OpenAI's official Python SDK for backend integration with the chat completions API.

### Rationale
- Official SDK provides better reliability, consistent updates, and community support
- Well-documented with examples and error handling
- Compatible with existing Python/ FastAPI stack
- Supports streaming responses for better UX

### Alternatives considered
- Direct HTTP requests to OpenAI API: More complex error handling and maintenance
- Third-party wrappers: Potential for outdated implementations or lack of support

### Implementation details
- Use `openai.ChatCompletion.create()` method for synchronous calls
- Implement proper error handling for API limits and failures
- Include retry logic for transient failures
- Add rate limiting to prevent exceeding API quotas

## 2. Frontend Chat UI Component

### Decision
Implement a custom chat UI using existing Radix UI primitives rather than OpenAI ChatKit.

### Rationale
- Better integration with existing design system and Tailwind CSS
- Maintains consistency with current application UI/UX
- Greater control over customization and branding
- Avoids additional external dependencies

### Alternatives considered
- OpenAI ChatKit: Would require additional styling to match existing design
- Third-party chat components: May not align with design system
- Building from scratch with basic HTML/CSS: Would be time-consuming

### Implementation details
- Use Radix UI primitives for accessible components
- Implement message bubbles with visual distinction between user and AI
- Add loading indicators during AI response generation
- Include error handling with retry functionality
- Ensure responsive design across all device sizes

## 3. Rate Limiting Strategy

### Decision
Implement database-based rate limiting per user with configurable limits.

### Rationale
- Maintains stateless backend architecture (no in-memory storage)
- Provides persistence across server restarts
- Allows for flexible configuration and monitoring
- Enables enforcement of fair usage policies

### Alternatives considered
- In-memory cache (Redis): Would require additional infrastructure
- External service: Adds complexity and potential points of failure
- Simple time-based blocking: Less flexible than database approach

### Implementation details
- Track request counts and timestamps in database
- Create rate_limit_records table with user_id, request_count, and window_start
- Implement configurable limits (e.g., 10 requests per minute per user)
- Return 429 status code when limits are exceeded
- Clean up old records periodically to prevent database bloat

## 4. Message Ordering and Retrieval

### Decision
Use timestamp-based ordering with UUIDv7 for consistent chronological sorting.

### Rationale
- Timestamps provide natural chronological ordering
- UUIDv7 includes timestamp component for reliable sorting
- Database indexes can efficiently handle timestamp-based queries
- Ensures messages appear in correct sequence regardless of insertion order

### Implementation details
- Use `datetime.utcnow()` for consistent timestamp generation
- Implement database indexes on conversation_id and timestamp
- Fetch messages with ORDER BY clause for chronological display
- Consider pagination for conversations with many messages

## 5. Conversation Identification and Resumption

### Decision
Use UUID-based conversation IDs stored client-side (with proper security measures).

### Rationale
- UUIDs provide globally unique identifiers without coordination
- Stateless backend can validate conversation ownership via user_id
- Client can resume conversations without server-side session storage
- Secure when combined with proper authentication

### Implementation details
- Generate UUID for new conversations on first message
- Validate conversation ownership on each request (user_id matches token)
- Return conversation_id to client for subsequent requests
- Implement secure storage of conversation_id in browser (with proper security headers)

## 6. Error Handling and Resilience

### Decision
Implement comprehensive error handling with graceful degradation.

### Rationale
- AI services may be temporarily unavailable
- Network issues can interrupt requests
- Graceful handling improves user experience
- Proper logging enables debugging and monitoring

### Implementation details
- Catch and handle OpenAI API errors appropriately
- Implement client-side retry mechanisms with exponential backoff
- Provide meaningful error messages to users
- Log errors for monitoring and debugging purposes
- Fallback responses when AI service is unavailable