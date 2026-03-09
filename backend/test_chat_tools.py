"""
Test script for chat tool execution.
Tests intent detection and tool execution.
"""

import asyncio
import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from app.mcp_tool_executor import get_executor


async def test_intent_detection():
    """Test intent detection for various messages."""
    executor = get_executor()
    await executor.initialize()
    
    # Test messages
    test_messages = [
        "add task buy groceries",
        "create task finish homework",
        "show my tasks",
        "list all tasks",
        "complete task abc123",
        "delete task xyz789",
        "hello how are you",  # Should not trigger any tool
        "what can you do?",  # Should not trigger any tool
    ]
    
    print("=" * 60)
    print("INTENT DETECTION TESTS")
    print("=" * 60)
    
    for message in test_messages:
        tool_name, params = executor._detect_intent(message)
        print(f"\nMessage: '{message}'")
        print(f"  Detected tool: {tool_name}")
        print(f"  Parameters: {params}")


async def test_tool_execution():
    """Test actual tool execution with a test user."""
    from auth.jwt_handler import create_access_token
    from sqlmodel import Session, select
    from database.engine import get_engine
    from models.user import User
    
    executor = get_executor()
    await executor.initialize()
    
    if not executor._tools_available:
        print("\nTools not available. Skipping execution tests.")
        return
    
    print("\n" + "=" * 60)
    print("TOOL EXECUTION TESTS")
    print("=" * 60)
    
    # Get or create a test user
    engine = get_engine()
    with Session(engine) as session:
        # Find first user or create one
        user = session.exec(select(User)).first()
        if not user:
            print("No users found. Please create a user first.")
            return
        
        print(f"\nUsing test user: {user.email} (ID: {user.id})")
        
        # Create JWT token
        jwt_token = create_access_token({"sub": str(user.id), "user_id": str(user.id)})
        
        # Test list tasks
        print("\n--- Testing list_tasks ---")
        result = await executor.execute_tool("list_tasks", {}, jwt_token)
        print(f"Result: {result}")
        
        # Test add task
        print("\n--- Testing add_task ---")
        result = await executor.execute_tool(
            "add_task",
            {"title": "Test Task from Chat", "description": "Created via chat tool test"},
            jwt_token
        )
        print(f"Result: {result}")
        
        # Test list tasks again
        print("\n--- Testing list_tasks (after add) ---")
        result = await executor.execute_tool("list_tasks", {}, jwt_token)
        print(f"Result: {result}")
        
        # Test full message processing
        print("\n--- Testing process_message: 'add task buy milk' ---")
        tool_called, response, tool_result = await executor.process_message(
            "add task buy milk",
            jwt_token
        )
        print(f"Tool called: {tool_called}")
        print(f"Response: {response}")
        print(f"Tool result: {tool_result}")
        
        # Test full message processing for list
        print("\n--- Testing process_message: 'show my tasks' ---")
        tool_called, response, tool_result = await executor.process_message(
            "show my tasks",
            jwt_token
        )
        print(f"Tool called: {tool_called}")
        print(f"Response: {response}")
        print(f"Tool result: {tool_result}")


async def main():
    """Run all tests."""
    print("Starting Chat Tool Tests...")
    await test_intent_detection()
    await test_tool_execution()
    print("\n" + "=" * 60)
    print("TESTS COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
