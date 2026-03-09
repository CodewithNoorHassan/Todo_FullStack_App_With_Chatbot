from typing import Optional, List
from sqlmodel import Session, select
from models.conversation import Conversation
from models.message import Message
from models.user import User
from datetime import datetime
import uuid
import re
import os
from services.chat.rate_limiter import RateLimiter
from app.mcp_tool_executor import get_executor, MCPToolExecutor


class ChatService:
    """
    Service class for handling chat-related business logic.
    Manages conversations, messages, and interactions with the AI service.
    Now integrated with MCP tools for task operations.
    """

    def __init__(self):
        self.rate_limiter = RateLimiter()
        self.mcp_executor: Optional[MCPToolExecutor] = None

    async def initialize_mcp(self, jwt_token: str):
        """Initialize MCP executor if not already initialized."""
        if self.mcp_executor is None:
            self.mcp_executor = get_executor()
            try:
                await self.mcp_executor.initialize()
                print("MCP executor initialized successfully")
            except Exception as e:
                print(f"Warning: MCP executor initialization failed: {e}")

    def create_new_conversation(self, user_id: uuid.UUID, db_session: Session) -> Conversation:
        conversation = Conversation(
            user_id=user_id,
            title="New Conversation"
        )
        db_session.add(conversation)
        db_session.commit()
        db_session.refresh(conversation)
        return conversation

    def get_conversation_by_id(self, conversation_id: uuid.UUID, db_session: Session) -> Optional[Conversation]:
        statement = select(Conversation).where(Conversation.id == conversation_id)
        return db_session.exec(statement).first()

    def get_conversation_messages(self, conversation_id: uuid.UUID, db_session: Session) -> List[Message]:
        statement = select(Message).where(
            Message.conversation_id == conversation_id
        ).order_by(Message.sequence_number.asc())
        return db_session.exec(statement).all()

    def add_message_to_conversation(
        self,
        conversation_id: uuid.UUID,
        user_id: uuid.UUID,
        role: str,
        content: str,
        sequence_number: int,
        db_session: Session
    ) -> Message:
        message = Message(
            conversation_id=conversation_id,
            user_id=user_id,
            role=role,
            content=content,
            sequence_number=sequence_number
        )
        db_session.add(message)
        db_session.commit()
        db_session.refresh(message)
        return message

    def build_message_history(self, conversation_id: uuid.UUID, db_session: Session) -> List[dict]:
        messages = self.get_conversation_messages(conversation_id, db_session)
        history = []
        for msg in messages:
            history.append({
                "role": msg.role,
                "content": msg.content
            })
        return history

    async def generate_ai_response_with_mcp(
        self,
        user_message: str,
        jwt_token: str,
        message_history: Optional[List[dict]] = None
    ) -> str:
        """
        Generate AI response using MCP tools with intent detection.
        Prioritizes direct tool execution over OpenAI for task operations.
        """
        try:
            print(f"[CHAT] Processing message: '{user_message}'")
            print(f"[CHAT] JWT token: {jwt_token[:30] if len(jwt_token) > 30 else jwt_token}...")

            from app.mcp_tool_executor import get_executor
            executor = get_executor()

            await executor.initialize()
            print(f"[CHAT] MCP initialized, tools_available={executor._tools_available}")

            if not executor._tools_available:
                print("[CHAT] WARNING: MCP tools unavailable")
            if executor._tools_available:
                print(f"[CHAT] Tools available, attempting intent detection...")

                import asyncio
                try:
                    # Increased timeout to 30 seconds
                    tool_called, response, result = await asyncio.wait_for(
                        executor.process_message(
                            user_message=user_message,
                            jwt_token=jwt_token,
                            message_history=message_history
                        ),
                        timeout=30.0
                    )

                    print(f"[CHAT] Tool called: {tool_called}, Response: '{response}'")
                    print(f"[CHAT] Result: {result is not None}")

                    if tool_called and response:
                        return response
                except asyncio.TimeoutError:
                    print(f"[CHAT] Tool execution timed out after 30s")
                except Exception as tool_error:
                    print(f"[CHAT] Tool execution error: {type(tool_error).__name__}: {tool_error}")
                    import traceback
                    traceback.print_exc()

            print(f"[CHAT] Using fallback rule-based response")
            return self._generate_basic_response(message_history or [], user_message)

        except Exception as e:
            print(f"[CHAT] MCP generation failed: {e}, using fallback")
            import traceback
            traceback.print_exc()
            return self._generate_basic_response(message_history or [], user_message)

    def _generate_basic_response(self, message_history: List[dict], user_message: str = "") -> str:
        """
        Smart rule-based fallback response that doesn't require OpenAI API.
        Handles common queries without burning API quota.
        """
        msg = user_message.lower().strip()

        # Greetings
        if re.search(r'\b(hi|hello|hey|salaam|greetings|assalam)\b', msg):
            return "Hello! I'm TaskMaster AI. I can help you manage your tasks. Try saying: **'add task: Buy groceries'** or **'show my tasks'**."

        # Help
        if re.search(r'\b(help|what can you do|how do you work|how to use|guide)\b', msg):
            return (
                "**TaskMaster AI - Quick Guide:**\n\n"
                "📌 **Add a task:** `add task with title Buy groceries`\n"
                "📋 **List tasks:** `show my tasks` or `list tasks`\n"
                "✅ **Complete a task:** `complete task` (with task ID)\n"
                "🗑️ **Delete a task:** `delete task` (with task ID)\n\n"
                "I connect directly to your task database via MCP tools!"
            )

        # Status / progress
        if re.search(r'\b(progress|status|how am i doing|summary|overview)\b', msg):
            return "To see a full overview of your tasks, try: **'show my tasks'** or visit the Dashboard for detailed analytics."

        # Default
        return (
            "I'm TaskMaster AI, designed for task management. I can:\n"
            "- **Add tasks:** 'add task with title [title]'\n"
            "- **List tasks:** 'show my tasks'\n"
            "- **Complete tasks:** 'complete task [id]'\n\n"
            "What would you like to do?"
        )

    def generate_ai_response(self, message_history: List[dict]) -> str:
        """Legacy method - kept for backward compatibility."""
        return self._generate_basic_response(message_history)

    def validate_user_conversation_access(
        self,
        user_id: uuid.UUID,
        conversation_id: uuid.UUID,
        db_session: Session
    ) -> bool:
        conversation = self.get_conversation_by_id(conversation_id, db_session)
        if not conversation:
            return False
        return conversation.user_id == user_id

    def check_rate_limit(self, user_id: uuid.UUID) -> bool:
        return self.rate_limiter.is_allowed(user_id)
