from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.auth import router as auth_router
from app.api.assignments import router as assignments_router
from app.api.student_access import router as student_access_router
from app.api.submissions import router as submissions_router
from app.api.disputes import router as disputes_router
from app.api.dashboard import router as dashboard_router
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

@app.on_event("startup")
async def startup_event():
    async with engine.begin() as conn:
        # Create all tables if they don't exist
        await conn.run_sync(Base.metadata.create_all)

app.include_router(auth_router, prefix="/api/auth", tags=["auth"])
app.include_router(assignments_router, prefix="/api/assignments", tags=["assignments"])
app.include_router(student_access_router, prefix="/api/student", tags=["student_access"])
app.include_router(submissions_router, prefix="/api/submissions", tags=["submissions"])
app.include_router(disputes_router, prefix="/api/disputes", tags=["disputes"])
app.include_router(dashboard_router, prefix="/api/dashboard", tags=["dashboard"])

@app.get("/")
def root():
    return {"message": "Welcome to Acadly API"}
