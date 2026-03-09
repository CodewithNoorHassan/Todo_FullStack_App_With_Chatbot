"""Test MCP client connection"""
import asyncio
import os
from app.mcp_client import MCPClient

async def test_mcp():
    client = MCPClient()
    try:
        print("Connecting to MCP server...")
        await client.connect("fake_jwt_token")
        print("Connected successfully!")
        
        # List tools
        tools = await client.session.list_tools()
        print(f"Available tools: {[t.name for t in tools.tools]}")
        
        # Test add_task
        result = await client.call_tool("add_task", {
            "jwt_token": "fake_jwt_token",
            "title": "Test Task",
            "description": "Testing MCP"
        })
        print(f"add_task result: {result}")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    finally:
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(test_mcp())
