"""
Seed script to add sample municipal agents for Tamil Nadu districts.
Run this after migration to populate the municipalagent table.
"""
from sqlalchemy.orm import Session
from app.db.session import SessionLocal
from app.db.models import MunicipalAgent

# Sample agents for major Tamil Nadu districts
SAMPLE_AGENTS = [
    {"name": "Rajesh Kumar", "district": "Chennai", "email": "rajesh.chennai@civicsense.gov.in", "phone": "+91-9876543210", "escalation_level": 2},
    {"name": "Priya Sharma", "district": "Chennai", "email": "priya.chennai@civicsense.gov.in", "phone": "+91-9876543211", "escalation_level": 3},
    {"name": "Anand Ravi", "district": "Coimbatore", "email": "anand.cbe@civicsense.gov.in", "phone": "+91-9876543212", "escalation_level": 2},
    {"name": "Lakshmi Devi", "district": "Madurai", "email": "lakshmi.madurai@civicsense.gov.in", "phone": "+91-9876543213", "escalation_level": 2},
    {"name": "Suresh Babu", "district": "Tiruchirappalli", "email": "suresh.trichy@civicsense.gov.in", "phone": "+91-9876543214", "escalation_level": 1},
    {"name": "Meena Krishnan", "district": "Salem", "email": "meena.salem@civicsense.gov.in", "phone": "+91-9876543215", "escalation_level": 1},
    {"name": "Vijay Mohan", "district": "Tirunelveli", "email": "vijay.tvl@civicsense.gov.in", "phone": "+91-9876543216", "escalation_level": 1},
    {"name": "Divya Raj", "district": "Erode", "email": "divya.erode@civicsense.gov.in", "phone": "+91-9876543217", "escalation_level": 1},
    {"name": "Karthik Subramanian", "district": "Vellore", "email": "karthik.vellore@civicsense.gov.in", "phone": "+91-9876543218", "escalation_level": 2},
    {"name": "Nithya Ramesh", "district": "Thoothukudi", "email": "nithya.tuticorin@civicsense.gov.in", "phone": "+91-9876543219", "escalation_level": 1},
]

def seed_agents():
    """Add sample municipal agents to database"""
    db: Session = SessionLocal()
    
    try:
        # Check if agents already exist
        existing_count = db.query(MunicipalAgent).count()
        if existing_count > 0:
            print(f"⚠️  Database already has {existing_count} agents. Skipping seed.")
            return
        
        # Add sample agents
        for agent_data in SAMPLE_AGENTS:
            agent = MunicipalAgent(**agent_data)
            db.add(agent)
        
        db.commit()
        print(f"✅ Successfully added {len(SAMPLE_AGENTS)} municipal agents!")
        
        # Display summary
        for agent in SAMPLE_AGENTS:
            print(f"   - {agent['name']} ({agent['district']}) - Level {agent['escalation_level']}")
            
    except Exception as e:
        print(f"❌ Error seeding agents: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    seed_agents()
