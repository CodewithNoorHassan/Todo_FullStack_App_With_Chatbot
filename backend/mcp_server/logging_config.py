"""
MCP Logging Configuration

Structured JSON logging for MCP tool calls.
"""

import logging
import json
import sys
from datetime import datetime
from typing import Any


class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging."""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        # Add extra fields if present
        if hasattr(record, "tool_name"):
            log_data["tool_name"] = record.tool_name
        if hasattr(record, "duration_ms"):
            log_data["duration_ms"] = record.duration_ms
        if hasattr(record, "success"):
            log_data["success"] = record.success
        if hasattr(record, "error"):
            log_data["error"] = record.error
        
        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_data)


def setup_mcp_logging(log_level: str = "INFO") -> logging.Logger:
    """
    Setup logging for MCP server.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger("mcp-server")
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear existing handlers
    logger.handlers.clear()
    
    # Console handler with JSON formatter
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(JSONFormatter())
    logger.addHandler(console_handler)
    
    return logger


def log_tool_call_start(logger: logging.Logger, tool_name: str, arguments: dict) -> None:
    """Log the start of a tool call."""
    # Sanitize arguments (remove sensitive data)
    sanitized_args = {k: v for k, v in arguments.items() if k != "jwt_token"}
    
    extra = {"tool_name": tool_name}
    logger.info(
        f"Tool call started: {tool_name}",
        extra=extra
    )


def log_tool_call_success(
    logger: logging.Logger,
    tool_name: str,
    duration_ms: float
) -> None:
    """Log successful tool call completion."""
    extra = {"tool_name": tool_name, "duration_ms": duration_ms, "success": True}
    logger.info(
        f"Tool call succeeded: {tool_name}",
        extra=extra
    )


def log_tool_call_error(
    logger: logging.Logger,
    tool_name: str,
    error: Exception,
    duration_ms: float
) -> None:
    """Log tool call error."""
    extra = {
        "tool_name": tool_name,
        "duration_ms": duration_ms,
        "success": False,
        "error": str(error)
    }
    logger.error(
        f"Tool call failed: {tool_name}",
        extra=extra,
        exc_info=True
    )
