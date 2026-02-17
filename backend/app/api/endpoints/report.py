from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from app.api import deps
from app.db.models import Complaint, RiskZone
from fpdf import FPDF
import tempfile
import os

router = APIRouter()

@router.get("/generate")
def generate_report(db: Session = Depends(deps.get_db)):
    # Gather Data
    complaints = db.query(Complaint).order_by(Complaint.urgency_score.desc()).limit(10).all()
    risks = db.query(RiskZone).all()
    
    # Create PDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    pdf.cell(200, 10, txt="CivicSense Intelligence Report", ln=1, align="C")
    pdf.ln(10)
    
    pdf.set_font("Arial", size=10)
    pdf.cell(200, 10, txt=f"Generated on: {str(os.times())}", ln=1) # TODO use actual date
    pdf.ln(10)
    
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, txt="Top High Urgency Issues", ln=1)
    pdf.set_font("Arial", size=10)
    
    for c in complaints:
        pdf.cell(0, 10, txt=f"[{c.category}] Score: {c.urgency_score} - {c.title[:50]}...", ln=1)
        
    pdf.ln(10)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, txt="Active Risk Zones", ln=1)
    pdf.set_font("Arial", size=10)

    for r in risks:
        pdf.cell(0, 10, txt=f"Zone at {r.latitude}, {r.longitude} (Score: {r.risk_score})", ln=1)
        
    # Output to bytes
    pdf_bytes = pdf.output(dest='S').encode('latin-1')
    
    return Response(content=pdf_bytes, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=report.pdf"})
