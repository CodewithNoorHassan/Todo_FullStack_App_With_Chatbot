import pytest
from unittest.mock import MagicMock, patch
from sqlmodel import Session
from models.conversation import Conversation
from models.message import Message
from services.chat.chat_service import ChatService
from database.repositories.chat_repository import ConversationRepository, MessageRepository
import uuid
from datetime import datetime


@pytest.fixture
def mock_session():
    return MagicMock(spec=Session)


@pytest.fixture
def chat_service():
    with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
        return ChatService()


class TestChatService:
    def test_create_new_conversation(self, mock_session, chat_service):
        # Arrange
        user_id = uuid.uuid4()
        expected_conversation = Conversation(
            id=uuid.uuid4(),
            user_id=user_id,
            title="New Conversation",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        mock_session.add.return_value = None
        mock_session.commit.return_value = None
        mock_session.refresh.return_value = None
        
        # Act
        with patch.object(mock_session, 'add'), \
             patch.object(mock_session, 'commit'), \
             patch.object(mock_session, 'refresh'):
            result = chat_service.create_new_conversation(user_id, mock_session)
        
        # Assert
        assert isinstance(result, Conversation)
        assert result.user_id == user_id
        assert result.title == "New Conversation"
    
    def test_get_conversation_by_id(self, mock_session, chat_service):
        # Arrange
        conversation_id = uuid.uuid4()
        expected_conversation = Conversation(
            id=conversation_id,
            user_id=uuid.uuid4(),
            title="Test Conversation",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        mock_exec_result = MagicMock()
        mock_exec_result.first.return_value = expected_conversation
        mock_session.exec.return_value = mock_exec_result
        
        # Act
        result = chat_service.get_conversation_by_id(conversation_id, mock_session)
        
        # Assert
        assert result == expected_conversation
        assert result.id == conversation_id
    
    def test_validate_user_conversation_access_valid(self, mock_session, chat_service):
        # Arrange
        user_id = uuid.uuid4()
        conversation_id = uuid.uuid4()
        conversation = Conversation(
            id=conversation_id,
            user_id=user_id,
            title="Test Conversation",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        mock_exec_result = MagicMock()
        mock_exec_result.first.return_value = conversation
        mock_session.exec.return_value = mock_exec_result
        
        # Act
        result = chat_service.validate_user_conversation_access(user_id, conversation_id, mock_session)
        
        # Assert
        assert result is True
    
    def test_validate_user_conversation_access_invalid(self, mock_session, chat_service):
        # Arrange
        user_id = uuid.uuid4()
        other_user_id = uuid.uuid4()
        conversation_id = uuid.uuid4()
        conversation = Conversation(
            id=conversation_id,
            user_id=other_user_id,  # Different user
            title="Test Conversation",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        mock_exec_result = MagicMock()
        mock_exec_result.first.return_value = conversation
        mock_session.exec.return_value = mock_exec_result
        
        # Act
        result = chat_service.validate_user_conversation_access(user_id, conversation_id, mock_session)
        
        # Assert
        assert result is False


class TestConversationRepository:
    def test_create_conversation(self, mock_session):
        # Arrange
        repo = ConversationRepository(mock_session)
        user_id = uuid.uuid4()
        title = "Test Conversation"
        
        # Act
        result = repo.create_conversation(user_id, title)
        
        # Assert
        mock_session.add.assert_called_once()
        mock_session.commit.assert_called_once()
        mock_session.refresh.assert_called_once()
        assert isinstance(result, Conversation)
        assert result.user_id == user_id
        assert result.title == title
    
    def test_get_conversation_by_id(self, mock_session):
        # Arrange
        repo = ConversationRepository(mock_session)
        conversation_id = uuid.uuid4()
        expected_conversation = Conversation(
            id=conversation_id,
            user_id=uuid.uuid4(),
            title="Test Conversation",
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        mock_exec_result = MagicMock()
        mock_exec_result.first.return_value = expected_conversation
        mock_session.exec.return_value = mock_exec_result
        
        # Act
        result = repo.get_conversation_by_id(conversation_id)
        
        # Assert
        assert result == expected_conversation


class TestMessageRepository:
    def test_create_message(self, mock_session):
        # Arrange
        repo = MessageRepository(mock_session)
        conversation_id = uuid.uuid4()
        user_id = uuid.uuid4()
        role = "user"
        content = "Test message"
        sequence_number = 1
        
        # Act
        result = repo.create_message(conversation_id, user_id, role, content, sequence_number)
        
        # Assert
        mock_session.add.assert_called_once()
        mock_session.commit.assert_called_once()
        mock_session.refresh.assert_called_once()
        assert isinstance(result, Message)
        assert result.conversation_id == conversation_id
        assert result.user_id == user_id
        assert result.role == role
        assert result.content == content
        assert result.sequence_number == sequence_number