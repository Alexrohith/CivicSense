from app.db.session import SessionLocal
from app.db.models import Complaint, RiskZone, User

db = SessionLocal()
try:
    complaint_count = db.query(Complaint).count()
    risk_zone_count = db.query(RiskZone).count()
    user_count = db.query(User).count()
    
    print(f"Complaints: {complaint_count}")
    print(f"Risk Zones: {risk_zone_count}")
    print(f"Users: {user_count}")
    
    if complaint_count > 0:
        first_complaint = db.query(Complaint).first()
        print(f"Sample Complaint: {first_complaint.title} ({first_complaint.category})")
except Exception as e:
    print(f"Error: {e}")
finally:
    db.close()
