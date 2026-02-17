import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from backend.app.db.session import SessionLocal
from backend.app.db.models import User
from backend.app.core.security import get_password_hash

db = SessionLocal()
user = db.query(User).filter(User.email == "test@civicsense.com").first()

if user:
    print(f"Updating password for {user.email}")
    user.hashed_password = get_password_hash("password")
    db.commit()
    print("Password updated successfully to 'password'")
else:
    print("User test@civicsense.com not found")

db.close()
