import logging
from datetime import datetime
from typing import Optional
import uuid


class ChatLogger:
    """
    Logger class for chat interactions to provide comprehensive logging for debugging and monitoring.
    """
    
    def __init__(self, name: str = "chat_logger"):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        
        # Prevent adding handlers multiple times
        if not self.logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
    
    def log_user_message(
        self, 
        user_id: uuid.UUID, 
        conversation_id: uuid.UUID, 
        message_content: str,
        message_id: Optional[uuid.UUID] = None
    ):
        """
        Logs when a user sends a message.
        """
        self.logger.info(
            f"USER_MESSAGE - "
            f"user_id: {user_id}, "
            f"conversation_id: {conversation_id}, "
            f"message_id: {message_id}, "
            f"content: {message_content[:50]}{'...' if len(message_content) > 50 else ''}"
        )
    
    def log_assistant_response(
        self, 
        user_id: uuid.UUID, 
        conversation_id: uuid.UUID, 
        response_content: str,
        response_id: Optional[uuid.UUID] = None
    ):
        """
        Logs when the assistant generates a response.
        """
        self.logger.info(
            f"ASSISTANT_RESPONSE - "
            f"user_id: {user_id}, "
            f"conversation_id: {conversation_id}, "
            f"response_id: {response_id}, "
            f"content: {response_content[:50]}{'...' if len(response_content) > 50 else ''}"
        )
    
    def log_conversation_start(
        self, 
        user_id: uuid.UUID, 
        conversation_id: uuid.UUID, 
        title: Optional[str] = None
    ):
        """
        Logs when a new conversation is started.
        """
        self.logger.info(
            f"CONVERSATION_STARTED - "
            f"user_id: {user_id}, "
            f"conversation_id: {conversation_id}, "
            f"title: {title}"
        )
    
    def log_conversation_access(
        self, 
        user_id: uuid.UUID, 
        conversation_id: uuid.UUID
    ):
        """
        Logs when a conversation is accessed.
        """
        self.logger.info(
            f"CONVERSATION_ACCESSED - "
            f"user_id: {user_id}, "
            f"conversation_id: {conversation_id}"
        )
    
    def log_error(
        self, 
        user_id: Optional[uuid.UUID], 
        conversation_id: Optional[uuid.UUID], 
        error_message: str,
        endpoint: Optional[str] = None
    ):
        """
        Logs errors that occur during chat interactions.
        """
        self.logger.error(
            f"CHAT_ERROR - "
            f"user_id: {user_id}, "
            f"conversation_id: {conversation_id}, "
            f"endpoint: {endpoint}, "
            f"error: {error_message}"
        )
    
    def log_rate_limit_hit(
        self, 
        user_id: uuid.UUID
    ):
        """
        Logs when a user hits the rate limit.
        """
        self.logger.warning(
            f"RATE_LIMIT_HIT - "
            f"user_id: {user_id}"
        )
    
    def log_openai_api_call(
        self, 
        user_id: uuid.UUID, 
        conversation_id: uuid.UUID,
        tokens_used: Optional[int] = None
    ):
        """
        Logs OpenAI API calls for monitoring usage.
        """
        self.logger.info(
            f"OPENAI_API_CALL - "
            f"user_id: {user_id}, "
            f"conversation_id: {conversation_id}, "
            f"tokens_used: {tokens_used}"
        )