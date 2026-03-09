"""
MCP Authentication Helper

Validates JWT tokens for MCP tool calls.
"""

from jose import JWTError, jwt
from auth.config import auth_settings
from mcp_server.tools.errors import AuthenticationError


def validate_jwt_token(jwt_token: str) -> dict:
    """
    Validate a JWT token and extract user information.
    
    Args:
        jwt_token: JWT token string from the client
        
    Returns:
        Dictionary with user_id and email
        
    Raises:
        AuthenticationError: If token is invalid, expired, or malformed
    """
    if not jwt_token:
        raise AuthenticationError("JWT token is required")
    
    try:
        payload = jwt.decode(
            jwt_token,
            auth_settings.secret_key,
            algorithms=[auth_settings.algorithm]
        )
        
        # Extract user email from the token (stored in 'sub')
        user_email: str = payload.get("sub")
        if user_email is None:
            raise AuthenticationError("Invalid token: missing user email")
        
        # Extract user_id if available in payload
        user_id = payload.get("user_id") or payload.get("sub")
        
        return {
            "email": user_email,
            "user_id": user_id
        }
        
    except JWTError as e:
        raise AuthenticationError(f"Invalid token: {str(e)}")
    except Exception as e:
        raise AuthenticationError(f"Token validation failed: {str(e)}")
