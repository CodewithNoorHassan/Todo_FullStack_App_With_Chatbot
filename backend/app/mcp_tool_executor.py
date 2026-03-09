"""
MCP Tool Executor

Direct tool calling without OpenAI Agents SDK.
Detects user intent and calls appropriate MCP tools.
Now uses direct function calls instead of MCP protocol for reliability.
"""

import asyncio
import os
import re
import json
import uuid
from datetime import datetime
from typing import Optional, Tuple
from dotenv import load_dotenv

load_dotenv()


class MCPToolExecutor:
    """
    Executes task tools directly based on user intent detection.
    Uses direct database calls instead of MCP protocol for reliability.
    """

    def __init__(self):
        self._initialized = False
        self._tools_available = False

    async def initialize(self):
        """Initialize executor and verify database connectivity."""
        if self._initialized:
            return

        try:
            # Test database connectivity by importing models
            from models.task import Task
            from models.user import User
            from database.engine import get_engine
            
            # Quick health check
            engine = get_engine()
            self._tools_available = True
            self._initialized = True
            print("MCP Tool Executor initialized successfully - direct mode")
        except Exception as e:
            print(f"Warning: MCP Tool Executor initialization failed: {e}")
            self._initialized = False
            self._tools_available = False

    async def close(self):
        """Cleanup."""
        self._initialized = False
        self._tools_available = False
    
    def _detect_intent(self, user_message: str) -> Tuple[str, dict]:
        """
        Detect user intent and extract parameters.

        Returns:
            Tuple of (tool_name, parameters)
        """
        message = user_message.lower().strip()
        original_message = user_message.strip()

        # Create task patterns - more flexible and natural
        create_patterns = [
            r'add\s+task',
            r'create\s+task',
            r'make\s+task',
            r'new\s+task',
            r'add\s+a\s+task',
            r'create\s+a\s+task',
            r'i\s+want\s+to\s+add',
            r'i\s+need\s+to\s+add',
            r'i\s+want\s+to\s+create',
            r'i\s+need\s+to\s+create',
            r'please\s+add',
            r'please\s+create',
            r'can\s+you\s+add',
            r'can\s+you\s+create',
        ]

        for pattern in create_patterns:
            if re.search(pattern, message):
                title = "New Task"
                description = ""

                # Try to extract title and description explicitly
                # Pattern: "add task with title X and description Y"
                match_td = re.search(r'(?:add|create|make|new)\s+(?:a\s+)?task(?:\s+with)?(?:\s+title)?\s+(.+?)(?:\s+and)?(?:\s+description)?\s+(.+)', message)
                if match_td:
                    # This pattern is tricky, let's try to parse parts
                    parts = re.split(r'(?:with\s+title|title|and\s+description|description)', user_message, flags=re.IGNORECASE)
                    
                    # Clean up parts and assign
                    cleaned_parts = [p.strip() for p in parts if p.strip()]
                    
                    # Heuristic to find title and description
                    # Look for "title X" and "description Y"
                    title_match = re.search(r'(?:title\s+)([^,]+?)(?:$|\s+and\s+description|\s+description)', user_message, re.IGNORECASE)
                    desc_match = re.search(r'(?:description\s+)(.+)', user_message, re.IGNORECASE)

                    if title_match:
                        title = title_match.group(1).strip()
                    if desc_match:
                        description = desc_match.group(1).strip()
                    
                    # If only one part after the command, assume it's the title
                    if not title_match and not desc_match:
                        # Fallback to general extraction if specific keywords not found
                        # e.g., "add task buy groceries"
                        title_match_general = re.search(r'(?:add|create|make|new|to)\s+(?:a\s+)?(?:task\s+)?(?:to\s+)?(.+)', message)
                        if title_match_general:
                            title = title_match_general.group(1).strip()
                            title = re.sub(r'^(add|create|make|new|a|an|the|to)\s+', '', title, flags=re.IGNORECASE).strip()
                            if title.lower().startswith("task"):
                                title = title[4:].strip()
                            if not title:
                                title = "New Task"
                else:
                    # Original logic for simple title extraction
                    title_match = re.search(r'(?:add|create|make|new|to)\s+(?:a\s+)?(?:task\s+)?(?:to\s+)?(.+)', message)
                    title = title_match.group(1).strip() if title_match else original_message
                    # Clean up common prefixes
                    title = re.sub(r'^(add|create|make|new|a|an|the|to)\s+', '', title, flags=re.IGNORECASE).strip()
                    if title.lower().startswith("task"):
                        title = title[4:].strip()
                    if not title:
                        title = "New Task"

                if len(title) > 100:
                    title = title[:97] + "..."
                if len(description) > 500:
                    description = description[:497] + "..."

                return "add_task", {"title": title, "description": description}

        # List tasks patterns
        list_patterns = [
            r'show\s+(?:my\s+)?tasks',
            r'show\s+all\s+tasks',
            r'list\s+(?:my\s+)?tasks',
            r'list\s+all\s+tasks',
            r'get\s+(?:my\s+)?tasks',
            r'what\s+(?:are\s+)?my\s+tasks',
            r'my\s+tasks',
            r'all\s+tasks',
            r'view\s+tasks',
            r'see\s+my\s+tasks',
            r'check\s+my\s+tasks',
            r'todo\s+list',
            r'to-do\s+list',
        ]

        for pattern in list_patterns:
            if re.search(pattern, message):
                return "list_tasks", {}

        # Complete task patterns
        complete_patterns = [
            r'complete\s+task',
            r'finish\s+task',
            r'done\s+task',
            r'mark\s+.*\s+complete',
            r'mark\s+task\s+as\s+done',
            r'mark\s+task\s+as\s+completed',
            r'i\s+finished\s+task',
            r'i\s+completed\s+task',
        ]

        for pattern in complete_patterns:
            if re.search(pattern, message):
                # Extract task ID if present
                id_match = re.search(r'(?:id|task\s+id|task)[:\s]*([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})', message, re.IGNORECASE)
                if id_match:
                    return "complete_task", {"task_id": id_match.group(1)}
                # Try to extract short ID
                short_id_match = re.search(r'(?:id|task\s+id|task)[:\s]*(\S+)', message)
                if short_id_match:
                    return "complete_task", {"task_id": short_id_match.group(1)}
                return "complete_task", {"task_id": ""}

        # Delete task patterns
        delete_patterns = [
            r'delete\s+task',
            r'remove\s+task',
            r'delete\s+a\s+task',
            r'remove\s+a\s+task',
            r'delete\s+the\s+task',
            r'remove\s+the\s+task',
            r'i\s+want\s+to\s+delete',
            r'i\s+need\s+to\s+delete',
        ]

        for pattern in delete_patterns:
            if re.search(pattern, message):
                # Extract task ID if present
                id_match = re.search(r'(?:id|task\s+id|task)[:\s]*([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})', message, re.IGNORECASE)
                if id_match:
                    return "delete_task", {"task_id": id_match.group(1)}
                # Try to extract short ID
                short_id_match = re.search(r'(?:id|task\s+id|task)[:\s]*(\S+)', message)
                if short_id_match:
                    return "delete_task", {"task_id": short_id_match.group(1)}
                return "delete_task", {"task_id": ""}

        # Update/Edit task patterns
        update_patterns = [
            r'edit\s+task',
            r'update\s+task',
            r'modify\s+task',
            r'change\s+task',
            r'edit\s+a\s+task',
            r'update\s+a\s+task',
            r'i\s+want\s+to\s+edit',
            r'i\s+need\s+to\s+update',
            r'rename\s+task',
        ]

        for pattern in update_patterns:
            if re.search(pattern, message):
                # Extract task ID if present
                id_match = re.search(r'(?:id|task\s+id|task)[:\s]*([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})', message, re.IGNORECASE)
                task_id = id_match.group(1) if id_match else ""
                # Try to extract short ID
                if not task_id:
                    short_id_match = re.search(r'(?:id|task\s+id|task)[:\s]*(\S+)', message)
                    if short_id_match:
                        task_id = short_id_match.group(1)
                return "update_task", {"task_id": task_id}

        # Default: no tool detected
        return None, {}
    
    async def execute_tool(
        self,
        tool_name: str,
        params: dict,
        jwt_token: str
    ) -> Optional[dict]:
        """
        Execute a task tool directly with the given parameters.
        Uses direct database calls instead of MCP protocol.

        Args:
            tool_name: Name of the tool to call
            params: Tool parameters
            jwt_token: JWT token for authentication

        Returns:
            Tool result or None if failed
        """
        if not self._initialized:
            await self.initialize()

        if not self._tools_available:
            print(f"[TOOL_EXEC] Tools not available")
            return None

        print(f"[TOOL_EXEC] Executing {tool_name} with params: {params.keys()}")
        try:
            # Import the direct tool implementations
            from mcp_server.tools.tasks import (
                add_task,
                list_tasks,
                update_task,
                complete_task,
                delete_task,
            )

            # Add JWT token to parameters
            params["jwt_token"] = jwt_token
            print(f"[TOOL_EXEC] Calling {tool_name}...")

            # Call the appropriate tool directly
            if tool_name == "add_task":
                result = await add_task(**params)
            elif tool_name == "list_tasks":
                result = await list_tasks(**params)
            elif tool_name == "update_task":
                result = await update_task(**params)
            elif tool_name == "complete_task":
                result = await complete_task(**params)
            elif tool_name == "delete_task":
                result = await delete_task(**params)
            else:
                print(f"[TOOL_EXEC] Unknown tool: {tool_name}")
                return None

            print(f"[TOOL_EXEC] Result: {result.get('success', 'N/A')}")
            return result

        except Exception as e:
            print(f"[TOOL_EXEC] Tool execution failed: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            return {"success": False, "error": str(e)}
    
    async def process_message(
        self,
        user_message: str,
        jwt_token: str,
        message_history: list = None
    ) -> Tuple[bool, str, Optional[dict]]:
        """
        Process a user message and execute tools if appropriate.

        Args:
            user_message: User's message text
            jwt_token: JWT token for authentication
            message_history: Optional conversation history

        Returns:
            Tuple of (tool_called, response_text, tool_result)
        """
        try:
            # Detect intent
            tool_name, params = self._detect_intent(user_message)
            print(f"[INTENT] Detected: {tool_name} for message: '{user_message}'")
            print(f"[INTENT] Params: {params}")

            if not tool_name:
                # No tool detected, return False to use basic AI response
                print(f"[INTENT] No tool matched, using fallback")
                return False, "", None

            # Verify tools are available
            if not self._tools_available:
                print(f"[TOOL_EXEC] Tools not available, using fallback")
                return False, "", None

            # Execute the tool with error handling
            try:
                result = await self.execute_tool(tool_name, params, jwt_token)
                print(f"[TOOL_EXEC] Result: {result}")
            except Exception as exec_error:
                print(f"[TOOL_EXEC_ERROR] {type(exec_error).__name__}: {exec_error}")
                import traceback
                traceback.print_exc()
                return True, f"I encountered an error while processing your request. Please try again.", None

            if result is None:
                return True, f"Failed to {tool_name.replace('_', ' ')}. Please try again.", result

            # Format response based on tool
            if tool_name == "add_task":
                if result.get("success"):
                    task = result.get("data", {})
                    response_text = f"I've created your task: \"{task.get('title', 'Untitled')}\""
                    if task.get('description'):
                        response_text += f" - {task.get('description')}"
                    return True, response_text, result
                else:
                    return True, f"Failed to create task: {result.get('error', 'Unknown error')}", result

            elif tool_name == "list_tasks":
                if result.get("success"):
                    data = result.get("data", {})
                    tasks = data.get("tasks", [])
                    if not tasks:
                        return True, "You don't have any tasks yet.", result

                    task_list = "\n".join([f"- **{t['title']}** (Status: {t['status'].replace('_', ' ').title()}, Priority: {t['priority'].title()})" for t in tasks[:10]])
                    total = data.get("total", len(tasks))
                    if total > 10:
                        task_list += f"\n\n... and {total - 10} more tasks."
                    return True, f"**Your tasks ({total} total):**\n{task_list}", result
                else:
                    return True, f"Failed to list tasks: {result.get('error', 'Unknown error')}", result

            elif tool_name == "complete_task":
                if result.get("success"):
                    return True, "✓ Task marked as completed!", result
                else:
                    return True, f"Failed to complete task: {result.get('error', 'Unknown error')}", result

            elif tool_name == "delete_task":
                if result.get("success"):
                    return True, "✓ Task deleted successfully.", result
                else:
                    return True, f"Failed to delete task: {result.get('error', 'Unknown error')}", result

            elif tool_name == "update_task":
                if result.get("success"):
                    task = result.get("data", {})
                    return True, f"✓ Task updated: \"{task.get('title', 'Untitled')}\"", result
                else:
                    return True, f"Failed to update task: {result.get('error', 'Unknown error')}", result

            return True, "Operation completed.", result
        except Exception as e:
            print(f"[PROCESS_ERROR] Unexpected error in process_message: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            # Return fallback to prevent crash
            return False, "", None


# Global executor instance
_executor: Optional[MCPToolExecutor] = None


def get_executor() -> MCPToolExecutor:
    """Get or create the global executor instance."""
    global _executor
    if _executor is None:
        _executor = MCPToolExecutor()
    return _executor
