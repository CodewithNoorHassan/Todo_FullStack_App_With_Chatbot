"""
MCP Server Main Module

Main entry point for the TaskMaster MCP server.
Implements stdio transport for MCP communication.
"""

import asyncio
import sys
import os

# Add backend directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from mcp_server.config import settings
from mcp_server.logging_config import setup_mcp_logging, log_tool_call_start, log_tool_call_success, log_tool_call_error
from mcp_server.tools.tasks import get_mcp_tools, call_task_tool
from datetime import datetime


# Initialize MCP server
server = Server(settings.mcp_server_name)

# Setup logging
logger = setup_mcp_logging(settings.mcp_log_level)


@server.list_tools()
async def list_tools() -> list[Tool]:
    """
    List all available MCP tools.
    
    Returns:
        List of Tool definitions for MCP protocol
    """
    logger.info("Listing available MCP tools")
    return get_mcp_tools()


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """
    Call an MCP tool with the provided arguments.
    
    Args:
        name: Name of the tool to call
        arguments: Dictionary of tool arguments
        
    Returns:
        List of TextContent responses from the tool
    """
    start_time = datetime.utcnow()
    
    try:
        logger.info(f"Tool call requested: {name}")
        log_tool_call_start(logger, name, arguments)
        
        # Route to appropriate tool handler
        result = await call_task_tool(name, arguments)
        
        # Calculate duration
        duration_ms = (datetime.utcnow() - start_time).total_seconds() * 1000
        log_tool_call_success(logger, name, duration_ms)
        
        # Return result as TextContent
        return [TextContent(type="text", text=str(result))]
        
    except Exception as e:
        duration_ms = (datetime.utcnow() - start_time).total_seconds() * 1000
        log_tool_call_error(logger, name, e, duration_ms)
        
        # Return error as TextContent
        error_response = {
            "success": False,
            "error": f"{type(e).__name__}: {str(e)}"
        }
        return [TextContent(type="text", text=str(error_response))]


async def main():
    """Main entry point for MCP server."""
    logger.info(f"Starting MCP server: {settings.mcp_server_name}")
    
    # Validate settings
    try:
        settings.validate()
        logger.info("Settings validated successfully")
    except ValueError as e:
        logger.error(f"Settings validation failed: {e}")
        sys.exit(1)
    
    # Run server with stdio transport
    async with stdio_server() as (read_stream, write_stream):
        logger.info("MCP server running with stdio transport")
        await server.run(
            read_stream,
            write_stream,
            initialization_options={}
        )


if __name__ == "__main__":
    asyncio.run(main())
