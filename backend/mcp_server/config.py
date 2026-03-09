"""
MCP Server Configuration

Environment variables and settings for MCP server.
"""

import os
from pydantic_settings import BaseSettings


class MCPSettings(BaseSettings):
    """MCP Server settings loaded from environment variables."""
    
    # Server Configuration
    mcp_server_name: str = "taskmaster-mcp"
    mcp_log_level: str = "info"
    
    # Database Configuration
    database_url: str = ""
    
    # Authentication Configuration
    secret_key: str = ""
    
    # Application Configuration
    app_env: str = "development"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"  # Ignore extra environment variables
    
    def validate(self) -> bool:
        """Validate required settings are present."""
        required = ["database_url", "secret_key"]
        missing = [field for field in required if not getattr(self, field)]
        
        if missing:
            raise ValueError(f"Missing required settings: {', '.join(missing)}")
        
        return True


# Global settings instance
settings = MCPSettings()
