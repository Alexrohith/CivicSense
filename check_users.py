import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from backend.app.db.session import SessionLocal
from backend.app.db.models import User

db = SessionLocal()
users = db.query(User).all()

print(f"Total Users: {len(users)}")
for u in users:
    print(f"ID: {u.id}, Email: {u.email}")

db.close()
