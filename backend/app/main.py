from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.auth import router as auth_router
from app.api.assignments import router as assignments_router
from app.api.student_access import router as student_access_router
from app.api.submissions import router as submissions_router
from app.api.disputes import router as disputes_router
from app.api.dashboard import router as dashboard_router
from app.services.email_service import _send_email
import traceback
from app.database import engine, Base
import app.models
from app.config import settings

app = FastAPI(title="Acadly Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL, "http://localhost:5173", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from sqlalchemy import text

@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        # Create all tables if they don't exist
        await conn.run_sync(Base.metadata.create_all)
        
        # Safely add new columns to professors table (ignore errors if they already exist)
        try:
            # Set default true for existing users
            await conn.execute(text("ALTER TABLE professors ADD COLUMN is_verified BOOLEAN DEFAULT TRUE"))
        except Exception:
            pass
            
        try:
            await conn.execute(text("ALTER TABLE professors ADD COLUMN verification_token VARCHAR"))
        except Exception:
            pass
            
        try:
            await conn.execute(text("ALTER TABLE professors ADD COLUMN reset_token VARCHAR"))
        except Exception:
            pass
            
        try:
            await conn.execute(text("ALTER TABLE professors ADD COLUMN reset_token_expiry TIMESTAMP"))
        except Exception:
            pass

@app.post("/api/debug-email")
async def debug_email(req: dict):
    # This will directly test the email function and return any exception traceback
    try:
        _send_email("Test Subject", "<p>Test Content</p>", req.get("email"))
        return {"status": "success", "message": "Email sent without raising exceptions. Check logs for success."}
    except Exception as e:
        return {"status": "error", "message": str(e), "traceback": traceback.format_exc()}

app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(assignments_router, prefix="/api/assignments", tags=["assignments"])
app.include_router(student_access_router, prefix="/api/student", tags=["student_access"])
app.include_router(submissions_router, prefix="/api/submissions", tags=["submissions"])
app.include_router(disputes_router, prefix="/api/disputes", tags=["disputes"])
app.include_router(dashboard_router, prefix="/api/dashboard", tags=["dashboard"])

@app.get("/")
def root():
    return {"message": "Welcome to Acadly API"}

@app.get("/health")
def health():
    """Health check endpoint for keep-alive pings and monitoring."""
    return {"status": "ok", "smtp_configured": bool(settings.SMTP_USERNAME and settings.SMTP_PASSWORD)}

