from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from typing import Optional
import uuid
from datetime import datetime, timezone
import asyncio

from auth.auth_handler import get_current_user
from database.session import get_session
from models.user import User
from models.conversation import Conversation
from models.message import Message
from services.chat.chat_service import ChatService
from auth.jwt_utils import get_current_user_id, validate_user_id_match
from database.repositories.chat_repository import ConversationRepository, MessageRepository
from auth.jwt_handler import create_access_token


router = APIRouter(prefix="/api", tags=["chat"])

# Pydantic models for request/response
from pydantic import BaseModel


class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    conversation_id: str
    response: str
    timestamp: datetime
    messages: list


class ConversationResponse(BaseModel):
    id: str
    title: Optional[str]
    created_at: datetime
    updated_at: datetime
    message_count: int


class ConversationsListResponse(BaseModel):
    conversations: list[ConversationResponse]
    total_count: int
    limit: int
    offset: int


class SingleConversationResponse(BaseModel):
    conversation: ConversationResponse
    messages: list


@router.get("/{user_id}/conversations", response_model=ConversationsListResponse)
async def get_user_conversations(
    user_id: str,
    limit: int = 10,
    offset: int = 0,
    token_user_id: uuid.UUID = Depends(get_current_user_id),
    db_session: Session = Depends(get_session)
):
    """
    Retrieve a list of user's conversations.
    """
    # Validate that the user ID in the token matches the user ID in the path
    path_user_id = uuid.UUID(user_id)
    if not validate_user_id_match(token_user_id, path_user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User ID in token does not match user ID in path"
        )
    
    # Limit values to prevent abuse
    if limit > 50:
        limit = 50
    if limit < 1:
        limit = 10
    
    conversation_repo = ConversationRepository(db_session)
    
    # Get conversations for the user
    conversations = conversation_repo.get_conversations_by_user(path_user_id)
    
    # Apply pagination
    paginated_conversations = conversations[offset:offset + limit]
    
    # Format the response
    formatted_conversations = []
    for conv in paginated_conversations:
        # Count messages in this conversation
        message_repo = MessageRepository(db_session)
        messages = message_repo.get_messages_by_conversation(conv.id)
        message_count = len(messages)
        
        formatted_conversations.append(
            ConversationResponse(
                id=str(conv.id),
                title=conv.title,
                created_at=conv.created_at,
                updated_at=conv.updated_at,
                message_count=message_count
            )
        )
    
    return ConversationsListResponse(
        conversations=formatted_conversations,
        total_count=len(conversations),
        limit=limit,
        offset=offset
    )


@router.get("/{user_id}/conversations/{conversation_id}", response_model=SingleConversationResponse)
async def get_single_conversation(
    user_id: str,
    conversation_id: str,
    token_user_id: uuid.UUID = Depends(get_current_user_id),
    db_session: Session = Depends(get_session)
):
    """
    Retrieve a specific conversation and its messages.
    """
    # Validate that the user ID in the token matches the user ID in the path
    path_user_id = uuid.UUID(user_id)
    if not validate_user_id_match(token_user_id, path_user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User ID in token does not match user ID in path"
        )
    
    conversation_uuid = uuid.UUID(conversation_id)
    
    # Initialize repository
    conversation_repo = ConversationRepository(db_session)
    
    # Get the conversation
    conversation = conversation_repo.get_conversation_by_id(conversation_uuid)
    
    # Verify that the conversation belongs to the user
    if not conversation or conversation.user_id != path_user_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )
    
    # Get messages for the conversation
    message_repo = MessageRepository(db_session)
    messages = message_repo.get_messages_by_conversation(conversation_uuid)
    
    # Format the conversation response
    conversation_response = ConversationResponse(
        id=str(conversation.id),
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        message_count=len(messages)
    )
    
    # Format the messages
    formatted_messages = []
    for msg in messages:
        formatted_messages.append({
            "id": str(msg.id),
            "role": msg.role,
            "content": msg.content,
            "timestamp": msg.timestamp
        })
    
    return SingleConversationResponse(
        conversation=conversation_response,
        messages=formatted_messages
    )


@router.post("/{user_id}/chat", response_model=ChatResponse)
async def chat_with_ai(
    user_id: str,
    request: ChatRequest,
    token_user_id: uuid.UUID = Depends(get_current_user_id),
    db_session: Session = Depends(get_session)
):
    """
    Send a message to the AI assistant and receive a response.
    Now with MCP tool integration for task operations.
    """
    # Validate that the user ID in the token matches the user ID in the path
    path_user_id = uuid.UUID(user_id)
    if not validate_user_id_match(token_user_id, path_user_id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User ID in token does not match user ID in path"
        )

    # Initialize services and repositories
    chat_service = ChatService()
    conversation_repo = ConversationRepository(db_session)
    message_repo = MessageRepository(db_session)

    # Check rate limit
    if not chat_service.check_rate_limit(token_user_id):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Rate limit exceeded"
        )

    # Get or create conversation
    conversation: Conversation
    if request.conversation_id:
        # Validate that the user has access to this conversation
        conversation_uuid = uuid.UUID(request.conversation_id)
        if not chat_service.validate_user_conversation_access(token_user_id, conversation_uuid, db_session):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to this conversation"
            )
        conversation = chat_service.get_conversation_by_id(conversation_uuid, db_session)
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
    else:
        # Create a new conversation
        conversation = chat_service.create_new_conversation(token_user_id, db_session)

    # Add user message to conversation
    # First, get the sequence number for the new message
    existing_messages = chat_service.get_conversation_messages(conversation.id, db_session)
    sequence_number = len(existing_messages) + 1

    user_message = chat_service.add_message_to_conversation(
        conversation_id=conversation.id,
        user_id=token_user_id,
        role="user",
        content=request.message,
        sequence_number=sequence_number,
        db_session=db_session
    )

    # Build message history for AI processing
    message_history = chat_service.build_message_history(conversation.id, db_session)

    # Create JWT token for MCP authentication
    jwt_token = create_access_token({"sub": str(token_user_id), "user_id": str(token_user_id)})

    # Generate AI response with MCP tool integration
    ai_response = await chat_service.generate_ai_response_with_mcp(
        user_message=request.message,
        jwt_token=jwt_token,
        message_history=message_history
    )

    # Add AI response to conversation
    ai_sequence_number = sequence_number + 1
    ai_message = chat_service.add_message_to_conversation(
        conversation_id=conversation.id,
        user_id=token_user_id,  # Technically the AI is responding, but associate with user
        role="assistant",
        content=ai_response,
        sequence_number=ai_sequence_number,
        db_session=db_session
    )

    # Prepare response
    all_messages = chat_service.get_conversation_messages(conversation.id, db_session)
    formatted_messages = []
    for msg in all_messages:
        formatted_messages.append({
            "id": str(msg.id),
            "role": msg.role,
            "content": msg.content,
            "timestamp": msg.timestamp
        })

    return ChatResponse(
        conversation_id=str(conversation.id),
        response=ai_response,
        timestamp=datetime.now(timezone.utc),
        messages=formatted_messages
    )