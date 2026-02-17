from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api.api import api_router

app = FastAPI(
    title="CivicSense API",
    description="AI-Powered Multi-Input Predictive Civic Intelligence Platform",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
)

# Set all CORS enabled origins
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["*"],
        expose_headers=["*"],
    )

app.include_router(api_router, prefix=settings.API_V1_STR)

from app.db import models
from app.db.session import engine, SessionLocal

# Create tables
models.Base.metadata.create_all(bind=engine)

@app.on_event("startup")
def init_db():
    db = SessionLocal()
    try:
        # Create default user if not exists
        user = db.query(models.User).filter(models.User.email == "test@civicsense.com").first()
        if not user:
            user = models.User(
                email="test@civicsense.com",
                hashed_password="hashed_password_here",
                full_name="Test User",
                is_active=True
            )
            db.add(user)
            db.commit()
        
        # Create second user for testing (ID 2)
        user2 = db.query(models.User).filter(models.User.email == "user2@civicsense.com").first()
        if not user2:
            user2 = models.User(
                email="user2@civicsense.com",
                hashed_password="hashed_password_here",
                full_name="Second Test User",
                is_active=True
            )
            db.add(user2)
            db.commit()
    except Exception as e:
        print(f"Error initializing DB: {e}")
    finally:
        db.close()

@app.get("/")
def root():
    return {"message": "Welcome to CivicSense API"}

# Wrapper to be used by Uvicorn
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
