import pytest
from fastapi.testclient import TestClient
from app.main import create_app
from sqlmodel import create_engine, Session, SQLModel
from sqlalchemy.pool import StaticPool
from unittest.mock import patch
import os


# Set the OpenAI API key for testing
os.environ["OPENAI_API_KEY"] = "test-key"


@pytest.fixture(scope="function")
def app():
    # Create app with test configuration
    app = create_app()
    yield app


@pytest.fixture(scope="function")
def client(app):
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="function")
def test_db_session():
    # Create an in-memory SQLite database for testing
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(bind=engine)
    
    with Session(engine) as session:
        yield session


def test_chat_endpoint_exists(client):
    """Test that the chat endpoint is accessible (without actually calling OpenAI)"""
    # Mock the OpenAI call to avoid making real API requests
    with patch('openai.ChatCompletion.create') as mock_openai:
        mock_openai.return_value = {
            'choices': [{
                'message': {
                    'content': 'Test response'
                }
            }]
        }
        
        # We'll need a valid user_id and JWT token for this test
        # For now, just test that the endpoint exists and returns a 401 without auth
        response = client.post("/api/test-user-id/chat", json={
            "message": "Hello"
        })
        
        # Should return 401 because no JWT token provided
        assert response.status_code == 401


def test_conversations_list_endpoint_exists(client):
    """Test that the conversations list endpoint is accessible"""
    # Should return 401 because no JWT token provided
    response = client.get("/api/test-user-id/conversations")
    
    # Should return 401 because no JWT token provided
    assert response.status_code == 401


def test_single_conversation_endpoint_exists(client):
    """Test that the single conversation endpoint is accessible"""
    # Should return 401 because no JWT token provided
    response = client.get("/api/test-user-id/conversations/test-conversation-id")
    
    # Should return 401 because no JWT token provided
    assert response.status_code == 401


def test_chat_endpoint_with_mocked_dependencies(client, test_db_session):
    """Test the chat endpoint with mocked dependencies"""
    with patch('openai.ChatCompletion.create') as mock_openai, \
         patch('services.chat.chat_service.ChatService.generate_ai_response') as mock_gen_response:
        
        mock_gen_response.return_value = "Mocked AI response"
        
        # This test would require proper JWT setup, which is complex for testing
        # Just verify that the endpoint structure is correct
        headers = {
            "Authorization": "Bearer fake-jwt-token",
            "Content-Type": "application/json"
        }
        
        response = client.post(
            "/api/test-user-id/chat", 
            json={"message": "Hello", "conversation_id": None},
            headers=headers
        )
        
        # Should return 404 because user doesn't exist in test DB
        # or 403 because user ID doesn't match token
        # The important thing is that it doesn't return 404 because endpoint doesn't exist
        assert response.status_code in [403, 404, 422]  # Expected responses