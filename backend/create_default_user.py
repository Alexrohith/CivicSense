"""
Create a default user for complaint submissions
"""
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.db.models import User

def create_default_user():
    """Create a default user for public complaint submissions"""
    db: Session = SessionLocal()
    
    try:
        # Check if default user exists
        existing_user = db.query(User).filter(User.email == "public@civicsense.gov.in").first()
        if existing_user:
            print(f"✅ Default user already exists (ID: {existing_user.id})")
            return existing_user.id
        
        # Create default user (simple password hash for demo)
        default_user = User(
            email="public@civicsense.gov.in",
            full_name="Public User",
            hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYqVqN4xWyy",  # "public123"
            is_active=True,
            is_superuser=False
        )
        
        db.add(default_user)
        db.commit()
        db.refresh(default_user)
        
        print(f"✅ Created default user (ID: {default_user.id})")
        print(f"   Email: public@civicsense.gov.in")
        print(f"   This user will be used for all public complaint submissions")
        
        return default_user.id
            
    except Exception as e:
        print(f"❌ Error creating default user: {e}")
        db.rollback()
        return None
    finally:
        db.close()

if __name__ == "__main__":
    create_default_user()
