"""
MCP Client for OpenAI Agents SDK

Provides MCP tool integration for the chat service.
"""

import asyncio
import os
from typing import Any, Optional
from dotenv import load_dotenv
from agents import Agent, Runner
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Load environment variables from backend/.env
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
load_dotenv(env_path)


class MCPClient:
    """
    MCP Client that connects OpenAI Agents SDK to MCP tools.
    """
    
    def __init__(self):
        self.server_script = os.path.join(
            os.path.dirname(os.path.dirname(__file__)),
            "mcp_server",
            "server.py"
        )
        self.session: Optional[ClientSession] = None
        self.read_stream: Optional[Any] = None
        self.write_stream: Optional[Any] = None
        self.context: Optional[Any] = None
    
    async def connect(self, jwt_token: str):
        """
        Connect to MCP server and initialize session.
        
        Args:
            jwt_token: JWT token for authentication
        """
        # Configure MCP server parameters
        server_params = StdioServerParameters(
            command="python",
            args=[self.server_script],
            env={
                "DATABASE_URL": os.getenv("DATABASE_URL"),
                "SECRET_KEY": os.getenv("SECRET_KEY"),
                "MCP_LOG_LEVEL": "info"
            }
        )
        
        # Create stdio client
        self.context = stdio_client(server_params)
        self.read_stream, self.write_stream = await self.context.__aenter__()
        
        # Create session
        self.session = ClientSession(self.read_stream, self.write_stream)
        await self.session.__aenter__()
        
        # Initialize session
        await self.session.initialize()
        
        # List available tools
        tools_response = await self.session.list_tools()
        print(f"MCP Client connected. Available tools: {[t.name for t in tools_response.tools]}")
    
    async def disconnect(self):
        """Close MCP session and streams."""
        if self.session:
            await self.session.__aexit__(None, None, None)
        if self.context:
            await self.context.__aexit__(None, None, None)
    
    async def call_tool(self, tool_name: str, arguments: dict) -> dict:
        """
        Call an MCP tool with the provided arguments.
        
        Args:
            tool_name: Name of the tool to call
            arguments: Tool arguments
            
        Returns:
            Tool response as dictionary
        """
        if not self.session:
            raise RuntimeError("MCP session not initialized. Call connect() first.")
        
        result = await self.session.call_tool(tool_name, arguments)
        
        # Parse the result (TextContent)
        if result.content and len(result.content) > 0:
            import json
            try:
                return json.loads(result.content[0].text)
            except (json.JSONDecodeError, IndexError):
                return {"success": False, "error": "Invalid tool response format"}
        
        return {"success": False, "error": "Empty tool response"}
    
    async def create_agent_with_tools(self, jwt_token: str) -> Agent:
        """
        Create an OpenAI Agent configured with MCP tools.
        
        Args:
            jwt_token: JWT token for authentication
            
        Returns:
            Configured Agent instance
        """
        # Get available tools
        tools_response = await self.session.list_tools()
        
        # Create agent with instructions
        agent = Agent(
            name="TaskMaster Assistant",
            instructions="""You are a helpful task management assistant. 
            You can help users create, list, update, complete, and delete tasks.
            Always use the available tools to perform task operations.
            When a user asks you to do something with tasks, use the appropriate tool.
            After successfully completing a task operation, provide a friendly summary.""",
            tools=tools_response.tools
        )
        
        return agent
    
    async def run_agent(self, agent: Agent, user_message: str) -> str:
        """
        Run the agent with a user message.
        
        Args:
            agent: The Agent instance
            user_message: User's message
            
        Returns:
            Agent's response text
        """
        result = await Runner.run(agent, user_message)
        return result.final_output


# Global MCP client instance
_mcp_client: Optional[MCPClient] = None


def get_mcp_client() -> MCPClient:
    """Get or create the global MCP client instance."""
    global _mcp_client
    if _mcp_client is None:
        _mcp_client = MCPClient()
    return _mcp_client
