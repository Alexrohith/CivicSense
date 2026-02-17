from fastapi import APIRouter
from app.api.endpoints import complaints, analytics, report

api_router = APIRouter()

api_router.include_router(complaints.router, prefix="/complaints", tags=["complaints"])
api_router.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
api_router.include_router(report.router, prefix="/report", tags=["report"])
