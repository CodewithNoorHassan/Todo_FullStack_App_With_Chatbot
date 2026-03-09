"""
MCP Error Types

Structured error responses for MCP tool operations.
"""

import json
from typing import Any, Optional


class MCPError(Exception):
    """Base exception for all MCP errors."""
    
    def __init__(self, message: str, details: Optional[dict] = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)
    
    def to_response(self) -> dict:
        """Convert error to structured JSON response."""
        return {
            "success": False,
            "error": f"{self.__class__.__name__}: {self.message}",
            "details": self.details
        }


class AuthenticationError(MCPError):
    """Raised when JWT authentication fails."""
    
    def __init__(self, message: str = "Authentication failed", details: Optional[dict] = None):
        super().__init__(message, details or {"code": "AUTHENTICATION_ERROR"})


class UnauthorizedError(MCPError):
    """Raised when user doesn't have permission for the operation."""
    
    def __init__(self, message: str = "Unauthorized access", details: Optional[dict] = None):
        super().__init__(message, details or {"code": "UNAUTHORIZED"})


class NotFoundError(MCPError):
    """Raised when a requested resource doesn't exist."""
    
    def __init__(self, message: str = "Resource not found", details: Optional[dict] = None):
        super().__init__(message, details or {"code": "NOT_FOUND"})


class ValidationError(MCPError):
    """Raised when input validation fails."""
    
    def __init__(self, message: str = "Validation failed", details: Optional[dict] = None):
        super().__init__(message, details or {"code": "VALIDATION_ERROR"})


class DatabaseError(MCPError):
    """Raised when database operations fail."""
    
    def __init__(self, message: str = "Database error", details: Optional[dict] = None):
        super().__init__(message, details or {"code": "DATABASE_ERROR"})


def create_error_response(error_type: str, message: str, details: Optional[dict] = None) -> dict:
    """
    Create a structured error response.
    
    Args:
        error_type: Type of error (AUTHENTICATION_ERROR, VALIDATION_ERROR, etc.)
        message: Human-readable error message
        details: Optional additional error details
        
    Returns:
        Structured error response dictionary
    """
    return {
        "success": False,
        "error": f"{error_type}: {message}",
        "details": details or {}
    }
