"""
Geo-Based District Routing Service for Tamil Nadu
Safe extension - runs as post-processing after complaint creation
"""
from sqlalchemy.orm import Session
from app.db.models import Complaint, MunicipalAgent

# Tamil Nadu District Boundaries (Bounding Box Approximation)
DISTRICT_BOUNDARIES = {
    "Chennai": {"lat_min": 12.82, "lat_max": 13.29, "lon_min": 80.10, "lon_max": 80.35},
    "Coimbatore": {"lat_min": 10.85, "lat_max": 11.20, "lon_min": 76.85, "lon_max": 77.15},
    "Madurai": {"lat_min": 9.80, "lat_max": 10.10, "lon_min": 77.90, "lon_max": 78.30},
    "Tiruchirappalli": {"lat_min": 10.70, "lat_max": 10.90, "lon_min": 78.60, "lon_max": 78.80},
    "Salem": {"lat_min": 11.55, "lat_max": 11.75, "lon_min": 78.05, "lon_max": 78.25},
    "Tirunelveli": {"lat_min": 8.65, "lat_max": 8.85, "lon_min": 77.60, "lon_max": 77.80},
    "Erode": {"lat_min": 11.25, "lat_max": 11.45, "lon_min": 77.60, "lon_max": 77.80},
    "Vellore": {"lat_min": 12.85, "lat_max": 13.05, "lon_min": 78.95, "lon_max": 79.20},
    "Thoothukudi": {"lat_min": 8.70, "lat_max": 8.90, "lon_min": 78.05, "lon_max": 78.20},
    "Dindigul": {"lat_min": 10.30, "lat_max": 10.45, "lon_min": 77.90, "lon_max": 78.05},
    "Thanjavur": {"lat_min": 10.70, "lat_max": 10.85, "lon_min": 79.10, "lon_max": 79.20},
    "Kanchipuram": {"lat_min": 12.75, "lat_max": 12.95, "lon_min": 79.65, "lon_max": 79.80},
    "Tiruppur": {"lat_min": 11.05, "lat_max": 11.15, "lon_min": 77.30, "lon_max": 77.40},
    "Cuddalore": {"lat_min": 11.65, "lat_max": 11.80, "lon_min": 79.70, "lon_max": 79.80},
    "Karur": {"lat_min": 10.90, "lat_max": 11.00, "lon_min": 78.05, "lon_max": 78.15},
    "Nagapattinam": {"lat_min": 10.70, "lat_max": 10.80, "lon_min": 79.80, "lon_max": 79.90},
    "Viluppuram": {"lat_min": 11.90, "lat_max": 12.05, "lon_min": 79.45, "lon_max": 79.55},
    "Ramanathapuram": {"lat_min": 9.30, "lat_max": 9.45, "lon_min": 78.75, "lon_max": 78.90},
    "Sivaganga": {"lat_min": 9.80, "lat_max": 9.95, "lon_min": 78.40, "lon_max": 78.55},
    "Virudhunagar": {"lat_min": 9.50, "lat_max": 9.65, "lon_min": 77.85, "lon_max": 78.00},
    "Theni": {"lat_min": 9.95, "lat_max": 10.10, "lon_min": 77.40, "lon_max": 77.55},
    "Namakkal": {"lat_min": 11.15, "lat_max": 11.30, "lon_min": 78.10, "lon_max": 78.25},
    "Dharmapuri": {"lat_min": 12.05, "lat_max": 12.20, "lon_min": 78.10, "lon_max": 78.25},
    "Krishnagiri": {"lat_min": 12.45, "lat_max": 12.60, "lon_min": 78.15, "lon_max": 78.30},
    "Pudukkottai": {"lat_min": 10.30, "lat_max": 10.45, "lon_min": 78.75, "lon_max": 78.90},
    "Ariyalur": {"lat_min": 11.10, "lat_max": 11.20, "lon_min": 79.05, "lon_max": 79.15},
    "Perambalur": {"lat_min": 11.20, "lat_max": 11.30, "lon_min": 78.85, "lon_max": 78.95},
    "Nilgiris": {"lat_min": 11.30, "lat_max": 11.50, "lon_min": 76.65, "lon_max": 76.85},
    "Tiruvannamalai": {"lat_min": 12.15, "lat_max": 12.30, "lon_min": 79.00, "lon_max": 79.15},
    "Kanyakumari": {"lat_min": 8.05, "lat_max": 8.25, "lon_min": 77.30, "lon_max": 77.50},
}


def detect_district(latitude: float, longitude: float) -> str:
    """
    Detect Tamil Nadu district from coordinates using bounding box.
    Returns district name or 'Unknown' if outside TN.
    """
    for district, bounds in DISTRICT_BOUNDARIES.items():
        if (bounds["lat_min"] <= latitude <= bounds["lat_max"] and
            bounds["lon_min"] <= longitude <= bounds["lon_max"]):
            return district
    
    return "Unknown"


def find_available_agent(district: str, urgency_score: float, db: Session):
    """
    Find the best available municipal agent for the district.
    Escalation logic: High urgency (>85) requires senior agents.
    """
    if urgency_score > 85:
        # Critical complaint - find senior/critical level agent
        agent = db.query(MunicipalAgent).filter(
            MunicipalAgent.district == district,
            MunicipalAgent.is_active == True,
            MunicipalAgent.escalation_level >= 2
        ).first()
        
        if agent:
            return agent
    
    # Normal complaint - find any active agent in district
    agent = db.query(MunicipalAgent).filter(
        MunicipalAgent.district == district,
        MunicipalAgent.is_active == True
    ).first()
    
    return agent


def route_complaint(complaint: Complaint, db: Session):
    """
    Post-processing routing after complaint is saved.
    
    IMPORTANT: This does NOT modify:
    - urgency_score (already calculated)
    - risk_flag (already set)
    - Any existing complaint fields
    
    Only adds:
    - district
    - assigned_agent_id
    - routing_status
    """
    # 1. Detect district from coordinates
    district = detect_district(complaint.latitude, complaint.longitude)
    complaint.district = district
    
    # 2. Find appropriate agent
    agent = find_available_agent(district, complaint.urgency_score, db)
    
    # 3. Assign agent if found
    if agent:
        complaint.assigned_agent_id = agent.id
        complaint.routing_status = "Assigned"
    else:
        complaint.routing_status = "Pending"
    
    # 4. Escalation logic (non-breaking addition)
    if complaint.urgency_score > 85 or complaint.risk_flag:
        complaint.routing_status = "Escalated"
    
    # Note: Caller must commit the changes
    return complaint
