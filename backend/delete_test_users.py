"""Delete test users from the database."""
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from sqlmodel import Session, select
from database.engine import get_engine
from models.user import User

engine = get_engine()

with Session(engine) as session:
    # Find test users
    test_emails = ["chattest@example.com", "chattest2@example.com", "test@example.com"]
    for email in test_emails:
        user = session.exec(select(User).where(User.email == email)).first()
        if user:
            print(f"Deleting user: {user.email} (ID: {user.id})")
            session.delete(user)
    
    session.commit()
    print("Done!")
