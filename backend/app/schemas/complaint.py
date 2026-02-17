from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel

class ComplaintBase(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    latitude: float
    longitude: float
    image_url: Optional[str] = None
    voice_url: Optional[str] = None

class ComplaintCreate(ComplaintBase):
    title: str
    category: str

class ComplaintUpdate(ComplaintBase):
    status: Optional[str] = None

class ComplaintInDBBase(ComplaintBase):
    id: int
    urgency_score: float
    image_label: Optional[str] = None
    speech_text: Optional[str] = None
    duplicate_group_id: Optional[int] = None
    risk_flag: bool
    status: str
    created_at: datetime
    owner_id: int

    class Config:
        from_attributes = True

class Complaint(ComplaintInDBBase):
    pass

class RiskZoneBase(BaseModel):
    name: str
    category: str
    latitude: float
    longitude: float
    radius: float
    risk_score: float

class RiskZone(RiskZoneBase):
    id: int
    created_at: datetime
    
    class Config:
        from_attributes = True
