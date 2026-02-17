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


@router.post("/", response_model=schemas.Complaint)
def create_complaint(
    title: str = Form(...),
    description: str = Form(...),
    latitude: float = Form(...),
    longitude: float = Form(...),
    user_id: int = Form(...),
    image: UploadFile = File(None),
    voice: UploadFile = File(None),
    db: Session = Depends(deps.get_db)
):
    try:
        image_path = None
        voice_path = None

        # ==============================
        # 1️⃣ SAVE FILES
        # ==============================

        if image:
            file_ext = image.filename.split(".")[-1]
            file_name = f"{uuid.uuid4()}.{file_ext}"
            image_path = os.path.join(UPLOAD_DIR, file_name)
            with open(image_path, "wb") as buffer:
                shutil.copyfileobj(image.file, buffer)

        if voice:
            file_ext = voice.filename.split(".")[-1]
            file_name = f"{uuid.uuid4()}.{file_ext}"
            voice_path = os.path.join(UPLOAD_DIR, file_name)
            with open(voice_path, "wb") as buffer:
                shutil.copyfileobj(voice.file, buffer)

        # ==============================
        # 2️⃣ IMAGE AI (YOLO)
        # ==============================

        image_label = None
        image_confidence = 0.0

        # ==============================
        # 3️⃣ VOICE PROCESSING
        # ==============================

        speech_text = None
        if voice_path:
            speech_text = voice_service.transcribe_audio(voice_path)
            if speech_text:
                description += f" [Audio Transcript: {speech_text}]"


        # 4️⃣ NLP & AI CLASSIFICATION
        # ==============================

        category = nlp_service.classify_complaint(title + " " + description)
        ai_analysis_text = "Standard priority based on text analysis."
        urgency = risk_service.calculate_urgency(title + " " + description, category)
        
        # ==============================
        # 5️⃣ IMAGE AI (YOLO)
        # ==============================
        
        severity_score = 0
        if image_path:
            detections = road_anomaly_service.detect(image_path)
            detections = [d for d in detections if d["confidence"] > 0.4]
            
            if detections:
                best_detection = max(detections, key=lambda x: x["confidence"])
                image_label = best_detection["label"]
                image_confidence = best_detection["confidence"]
                severity_score = best_detection.get("severity_score", 0)
                
                if image_label.lower() == "pothole":
                    category = "Roads"
                    
                    # Use exact severity score for fine-grained ranking
                    # Ensure urgency is at least 60 for any confirmed pothole
                    urgency = max(60, severity_score)
                    
                    if severity_score > 80:
                        ai_analysis_text = f"CRITICAL: Excessive Pothole Size ({severity_score}/100). High accident risk."
                    elif severity_score > 50:
                        ai_analysis_text = f"HIGH: Significant Pothole detected ({severity_score}/100)."
                    else:
                        ai_analysis_text = f"MEDIUM: Pothole detected ({severity_score}/100)."
            else:
                 image_label = "no_anomaly"


        # ==============================
        # 5️⃣ GENERALIZED AI SEVERITY (Water, Power, Sanitation)
        # ==============================
        
        # Only check if it's NOT a Road issue (Roads handled by YOLO above)
        if category != "Roads":
            # Combine title and description for analysis
            full_text = title + " " + description
            if speech_text: full_text += " " + speech_text
            
            ai_result = risk_service.calculate_keyword_severity(full_text, category)
            keyword_score = ai_result["score"]
            
            # Update urgency if keyword score is higher than standard NLP urgency
            if keyword_score > urgency:
                urgency = keyword_score
                
                # Format the AI Analysis string
                if keyword_score > 80:
                    ai_analysis_text = f"CRITICAL: {ai_result['reasoning']}. Immediate attention."
                elif keyword_score > 50:
                    ai_analysis_text = f"HIGH: {ai_result['reasoning']}."
                else:
                    ai_analysis_text = f"MEDIUM: {ai_result['reasoning']}."
            elif keyword_score > 0:
                 ai_analysis_text = f"Analyzed: {ai_result['reasoning']}."

        # ==============================
        # 5️⃣ DUPLICATE DETECTION
        # ==============================

        embedding_vector = nlp_service.get_embedding(title + " " + description)

        recent_complaints_q = db.query(Complaint).join(ComplaintEmbedding).limit(100).all()
        past_embeddings = []

        for c in recent_complaints_q:
            if c.embedding:
                past_embeddings.append({
                    'id': c.id,
                    'embedding': c.embedding.embedding_vector,
                    'duplicate_group_id': c.duplicate_group_id
                })

        is_duplicate, dup_group_id = nlp_service.check_duplicate(
            embedding_vector,
            past_embeddings
        )

        if is_duplicate and not dup_group_id:
            dup_group_id = int(uuid.uuid4().int >> 64)

        # ==============================
        # 6️⃣ RISK ANALYSIS
        # ==============================

        recent_in_area = db.query(Complaint).limit(50).all()

        is_risk = risk_service.detect_emerging_risk(
            type('obj', (object,), {'latitude': latitude, 'longitude': longitude}),
            recent_in_area
        )

        # If pothole detected → risk true
        if image_label and image_label.lower() == "pothole":
            is_risk = True

        # ==============================
        # 7️⃣ SAVE TO DATABASE
        # ==============================

        db_complaint = Complaint(
            title=title,
            description=description,
            category=category,
            urgency_score=urgency,
            latitude=latitude,
            longitude=longitude,
            image_url=image_path,
            image_label=image_label,
            ai_analysis=ai_analysis_text,
            voice_url=voice_path,
            speech_text=speech_text,
            duplicate_group_id=dup_group_id,
            risk_flag=is_risk,
            owner_id=user_id
        )

        db.add(db_complaint)
        db.commit()
        db.refresh(db_complaint)

        db_embedding = ComplaintEmbedding(
            complaint_id=db_complaint.id,
            embedding_vector=embedding_vector
        )
        db.add(db_embedding)
        db.commit()
        
        # Geo-routing extension (safe post-processing for Tamil Nadu)
        from app.services.geo_routing import route_complaint
        route_complaint(db_complaint, db)
        db.commit()  # Commit routing updates

        return db_complaint

    except Exception as e:
        import traceback
        traceback.print_exc()
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))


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

