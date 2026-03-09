import time
from typing import Dict
import uuid


class RateLimiter:
    """
    Implements database-based rate limiting per user.
    Tracks request counts and timestamps in memory for this implementation.
    In a production environment, this would use a database or Redis.
    """
    
    def __init__(self, requests_per_minute: int = 10):
        self.requests_per_minute = requests_per_minute
        self.request_log: Dict[uuid.UUID, list] = {}  # user_id -> list of timestamps
    
    def is_allowed(self, user_id: uuid.UUID) -> bool:
        """
        Checks if the user is allowed to make another request.
        """
        current_time = time.time()
        
        # Clean up old requests (older than 1 minute)
        if user_id in self.request_log:
            self.request_log[user_id] = [
                timestamp for timestamp in self.request_log[user_id]
                if current_time - timestamp < 60
            ]
        else:
            self.request_log[user_id] = []
        
        # Check if user has exceeded the limit
        if len(self.request_log[user_id]) >= self.requests_per_minute:
            return False
        
        # Add current request to log
        self.request_log[user_id].append(current_time)
        return True