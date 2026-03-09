"""
MCP Database Session Helper

Provides database session management for MCP tools.
"""

from contextlib import contextmanager
from sqlmodel import Session
from database.engine import get_engine


@contextmanager
def get_db_session():
    """
    Context manager for database sessions.
    
    Yields:
        sqlmodel.Session: Database session for MCP tool operations
        
    Usage:
        with get_db_session() as session:
            # Use session for database operations
            pass
    """
    engine = get_engine()
    session = Session(engine)
    try:
        yield session
    finally:
        session.close()
