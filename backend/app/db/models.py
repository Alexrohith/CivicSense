from sqlalchemy import Boolean, Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base_class import Base

class User(Base):
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean(), default=True)
    is_superuser = Column(Boolean(), default=False)
    complaints = relationship("Complaint", back_populates="owner")

class Complaint(Base):
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text, nullable=True)
    category = Column(String, index=True)  # Roads, Water, Electricity, etc.
    urgency_score = Column(Float, default=0.0)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    
    # Media & AI specific
    image_url = Column(String, nullable=True)
    image_label = Column(String, nullable=True)  # From MobileNet
    ai_analysis = Column(String, nullable=True)  # Detailed AI reasoning
    voice_url = Column(String, nullable=True)
    speech_text = Column(String, nullable=True)  # From Whisper
    
    # Risk & Duplication
    duplicate_group_id = Column(Integer, nullable=True)
    risk_flag = Column(Boolean, default=False)
    
    status = Column(String, default="open") # open, in_progress, resolved
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Geo-routing fields (nullable - safe extension for Tamil Nadu)
    district = Column(String, nullable=True, index=True)
    assigned_agent_id = Column(Integer, ForeignKey("municipalagent.id"), nullable=True)
    routing_status = Column(String, default="Pending")  # Pending, Assigned, Escalated
    
    owner_id = Column(Integer, ForeignKey("user.id"))
    owner = relationship("User", back_populates="complaints")
    assigned_agent = relationship("MunicipalAgent", back_populates="complaints")
    
    embedding = relationship("ComplaintEmbedding", back_populates="complaint", uselist=False)

class ComplaintEmbedding(Base):
    id = Column(Integer, primary_key=True, index=True)
    complaint_id = Column(Integer, ForeignKey("complaint.id"))
    embedding_vector = Column(JSON) # Storing list of floats
    complaint = relationship("Complaint", back_populates="embedding")

class RiskZone(Base):
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    category = Column(String)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    radius = Column(Float, default=500.0) # In meters
    risk_score = Column(Float, default=0.0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class MunicipalAgent(Base):
    """Municipal agents for Tamil Nadu district-based complaint routing"""
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    district = Column(String, nullable=False, index=True)  # Tamil Nadu district
    email = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    escalation_level = Column(Integer, default=1)  # 1=Normal, 2=Senior, 3=Critical
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship
    complaints = relationship("Complaint", back_populates="assigned_agent")
