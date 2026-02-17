from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from app.api import deps
from app.db.models import Complaint, ComplaintEmbedding, User
from app.services.nlp_service import nlp_service
from app.services.voice_service import voice_service
from app.services.risk_service import risk_service
from app.services.road_anomaly_service import road_anomaly_service
import shutil
import os
import uuid

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

from app import schemas


@router.patch("/{complaint_id}/resolve")
def resolve_complaint(
    complaint_id: int,
    db: Session = Depends(deps.get_db)
):
    """Mark a complaint as resolved."""
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    
    if not complaint:
        raise HTTPException(status_code=404, detail="Complaint not found")
    
    complaint.status = "resolved"
    db.commit()
    db.refresh(complaint)
    
    return {"message": "Complaint marked as resolved", "complaint_id": complaint_id}
