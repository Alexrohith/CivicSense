import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from backend.app.db.session import SessionLocal
from backend.app.db.models import Complaint, RiskZone, User

db = SessionLocal()
try:
    complaints = db.query(Complaint).all()
    zones = db.query(RiskZone).all()
    
    print(f"Total Complaints: {len(complaints)}")
    for c in complaints:
        print(f"ID: {c.id}, Title: {c.title}, Status: {c.status}")

    print(f"Total Risk Zones: {len(zones)}")
except Exception as e:
    print(f"Error: {e}")
finally:
    db.close()
