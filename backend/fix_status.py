"""
Quick script to fix status case mismatch in existing complaints
Run this once to update all existing complaints from OPEN to open
"""
from app.db.session import SessionLocal
from app.db.models import Complaint

def fix_status_case():
    db = SessionLocal()
    try:
        # Update all complaints with uppercase status to lowercase
        complaints = db.query(Complaint).all()
        updated_count = 0
        
        for complaint in complaints:
            if complaint.status == "OPEN":
                complaint.status = "open"
                updated_count += 1
            elif complaint.status == "RESOLVED":
                complaint.status = "resolved"
                updated_count += 1
            elif complaint.status == "IN_PROGRESS":
                complaint.status = "in_progress"
                updated_count += 1
        
        db.commit()
        print(f"✅ Updated {updated_count} complaints to lowercase status")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    fix_status_case()
