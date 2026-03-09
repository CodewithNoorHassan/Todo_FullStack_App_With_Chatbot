"""
Test the chat API directly.
"""

import asyncio
import httpx
import json
from datetime import datetime

async def test_chat_api():
    """Test chat API with various messages."""
    
    base_url = "http://localhost:8000"
    token = None
    user_id = None
    
    # First, register or login to get a token
    print("=== Registering/Logging in ===")
    async with httpx.AsyncClient(timeout=30.0) as client:
        # Generate unique email
        test_email = f"chattest{datetime.now().timestamp()}@example.com"
        
        # Try to register
        try:
            response = await client.post(
                f"{base_url}/api/auth/register",
                json={"email": test_email, "password": "testpassword123"}
            )
            print(f"Register response: {response.status_code}")
            if response.status_code == 200:
                print("Registration successful, now logging in...")
            else:
                print(f"Register may have failed (user might exist): {response.text[:100]}")
        except Exception as e:
            print(f"Register error: {e}")
        
        # Try to login
        try:
            response = await client.post(
                f"{base_url}/api/auth/login",
                json={"email": test_email, "password": "testpassword123"}
            )
            print(f"Login response: {response.status_code}")
            if response.status_code == 200:
                data = response.json()
                token = data.get("token")
                user_id = data.get("user", {}).get("id")
                print(f"Got token: {token[:20]}...")
                print(f"User ID: {user_id}")
            else:
                print(f"Login failed: {response.text}")
                return
        except Exception as e:
            print(f"Login error: {e}")
            return
        
        if not token or not user_id:
            print("No token or user ID received")
            return
        
        # Test chat messages
        test_messages = [
            "hello",
            "add task buy groceries",
            "show my tasks",
        ]
        
        for msg in test_messages:
            print(f"\n=== Testing: '{msg}' ===")
            try:
                response = await client.post(
                    f"{base_url}/api/{user_id}/chat",
                    headers={"Authorization": f"Bearer {token}"},
                    json={"message": msg}
                )
                print(f"Status: {response.status_code}")
                if response.status_code == 200:
                    data = response.json()
                    print(f"Response: {data.get('response', 'N/A')}")
                else:
                    print(f"Error: {response.status_code} - {response.text[:200]}")
            except httpx.RequestError as e:
                print(f"Request error: {type(e).__name__}: {e}")
            except Exception as e:
                print(f"Unexpected error: {type(e).__name__}: {e}")

if __name__ == "__main__":
    asyncio.run(test_chat_api())
