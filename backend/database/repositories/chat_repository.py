from typing import List, Optional
from sqlmodel import Session, select
from models.conversation import Conversation
from models.message import Message
import uuid


class ConversationRepository:
    """
    Repository class for handling Conversation data access operations.
    """
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_conversation(self, user_id: uuid.UUID, title: Optional[str] = None) -> Conversation:
        """
        Creates a new conversation in the database.
        """
        conversation = Conversation(
            user_id=user_id,
            title=title
        )
        self.session.add(conversation)
        self.session.commit()
        self.session.refresh(conversation)
        return conversation
    
    def get_conversation_by_id(self, conversation_id: uuid.UUID) -> Optional[Conversation]:
        """
        Retrieves a conversation by its ID.
        """
        statement = select(Conversation).where(Conversation.id == conversation_id)
        return self.session.exec(statement).first()
    
    def get_conversations_by_user(self, user_id: uuid.UUID) -> List[Conversation]:
        """
        Retrieves all conversations for a specific user.
        """
        statement = select(Conversation).where(Conversation.user_id == user_id).order_by(Conversation.updated_at.desc())
        return self.session.exec(statement).all()
    
    def update_conversation_title(self, conversation_id: uuid.UUID, title: str) -> Optional[Conversation]:
        """
        Updates the title of a conversation.
        """
        conversation = self.get_conversation_by_id(conversation_id)
        if conversation:
            conversation.title = title
            self.session.add(conversation)
            self.session.commit()
            self.session.refresh(conversation)
        return conversation
    
    def delete_conversation(self, conversation_id: uuid.UUID) -> bool:
        """
        Deletes a conversation by its ID.
        """
        conversation = self.get_conversation_by_id(conversation_id)
        if conversation:
            self.session.delete(conversation)
            self.session.commit()
            return True
        return False


class MessageRepository:
    """
    Repository class for handling Message data access operations.
    """
    
    def __init__(self, session: Session):
        self.session = session
    
    def create_message(
        self, 
        conversation_id: uuid.UUID, 
        user_id: uuid.UUID, 
        role: str, 
        content: str, 
        sequence_number: int
    ) -> Message:
        """
        Creates a new message in the database.
        """
        message = Message(
            conversation_id=conversation_id,
            user_id=user_id,
            role=role,
            content=content,
            sequence_number=sequence_number
        )
        self.session.add(message)
        self.session.commit()
        self.session.refresh(message)
        return message
    
    def get_message_by_id(self, message_id: uuid.UUID) -> Optional[Message]:
        """
        Retrieves a message by its ID.
        """
        statement = select(Message).where(Message.id == message_id)
        return self.session.exec(statement).first()
    
    def get_messages_by_conversation(self, conversation_id: uuid.UUID) -> List[Message]:
        """
        Retrieves all messages for a specific conversation, ordered by sequence number.
        """
        statement = select(Message).where(
            Message.conversation_id == conversation_id
        ).order_by(Message.sequence_number.asc())
        return self.session.exec(statement).all()
    
    def get_messages_by_user(self, user_id: uuid.UUID) -> List[Message]:
        """
        Retrieves all messages for a specific user.
        """
        statement = select(Message).where(Message.user_id == user_id)
        return self.session.exec(statement).all()
    
    def delete_message(self, message_id: uuid.UUID) -> bool:
        """
        Deletes a message by its ID.
        """
        message = self.get_message_by_id(message_id)
        if message:
            self.session.delete(message)
            self.session.commit()
            return True
        return False