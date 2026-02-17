from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.api import deps
from app.db.models import Complaint, RiskZone
from typing import List, Any

router = APIRouter()

@router.get("/summary")
def get_summary(db: Session = Depends(deps.get_db)) -> Any:
    total_complaints = db.query(Complaint).count()
    
    # Count by status
    pending = db.query(Complaint).filter(Complaint.status == "open").count()
    resolved = db.query(Complaint).filter(Complaint.status == "resolved").count()
    
    # High urgency: urgency_score >= 70
    high_urgency = db.query(Complaint).filter(Complaint.urgency_score >= 70).count()
    
    active_risks = db.query(RiskZone).count()
    
    avg_urgency = db.query(func.avg(Complaint.urgency_score)).scalar() or 0
    
    # Department distribution
    dept_dist = db.query(Complaint.category, func.count(Complaint.id)).group_by(Complaint.category).all()
    
    return {
        "total_complaints": total_complaints,
        "pending": pending,
        "resolved": resolved,
        "high_urgency": high_urgency,
        "active_risks": active_risks,
        "avg_urgency": round(avg_urgency, 2),
        "department_distribution": {cat: count for cat, count in dept_dist}
    }

@router.get("/trends")
def get_trends(db: Session = Depends(deps.get_db)) -> Any:
    # Weekly trend - simply group by date (created_at)
    # keeping it simple: last 7 days count? or just all time daily
    trends = db.query(
        func.date(Complaint.created_at).label("date"), 
        func.count(Complaint.id)
    ).group_by(func.date(Complaint.created_at)).all()
    
    return {
        "daily_trend": [{"date": str(d), "count": c} for d, c in trends]
    }

@router.get("/map-data")
def get_map_data(db: Session = Depends(deps.get_db)) -> Any:
    complaints = db.query(Complaint).all()
    zones = db.query(RiskZone).all()
    
    return {
        "complaints": [
            {
                "id": c.id,
                "lat": c.latitude, 
                "lng": c.longitude, 
                "category": c.category,
                "urgency": c.urgency_score,
                "risk_flag": c.risk_flag
            } for c in complaints
        ],
        "risk_zones": [
            {
                "lat": z.latitude,
                "lng": z.longitude,
                "radius": z.radius,
                "score": z.risk_score
            } for z in zones
        ]
    }

@router.get("/recent")
def get_recent_activity(db: Session = Depends(deps.get_db)) -> Any:
    # Sort by urgency_score DESC to show highest priority first
    complaints = db.query(Complaint).order_by(Complaint.urgency_score.desc()).limit(10).all()
    
    return [
        {
            "id": c.id,
            "title": c.title,
            "category": c.category,
            "urgency": c.urgency_score,
            "status": c.status,
            "created_at": c.created_at,
            "ai_analysis": c.ai_analysis,
            "image_label": c.image_label
        } for c in complaints
    ]

@router.get("/dashboard/district-summary")
def get_district_summary(db: Session = Depends(deps.get_db)) -> Any:
    """
    Tamil Nadu district-wise complaint aggregation.
    Shows total complaints, critical complaints, and assigned agents per district.
    """
    from sqlalchemy import case
    
    # Aggregate complaints by district
    summary = db.query(
        Complaint.district,
        func.count(Complaint.id).label("total"),
        func.sum(case((Complaint.urgency_score > 70, 1), else_=0)).label("critical"),
        func.sum(case((Complaint.routing_status == "Escalated", 1), else_=0)).label("escalated"),
        func.sum(case((Complaint.status == "resolved", 1), else_=0)).label("resolved")
    ).filter(Complaint.district.isnot(None)).group_by(Complaint.district).all()
    
    return {
        "districts": [
            {
                "name": district,
                "total": total,
                "critical": critical,
                "escalated": escalated,
                "resolved": resolved
            } 
            for district, total, critical, escalated, resolved in summary
        ]
    }
