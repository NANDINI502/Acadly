import secrets
from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.professor import Professor
from app.schemas.auth import (
    ProfessorRegister, ProfessorLogin, ProfessorResponse, TokenResponse,
    ForgotPasswordRequest, ResetPasswordRequest, MessageResponse
)
from app.services.auth_service import hash_password, verify_password, create_access_token
from app.middleware.auth import get_current_professor
from app.services.email_service import send_verification_email, send_password_reset_email
from app.config import settings

router = APIRouter()

@router.post("/register", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def register(prof_data: ProfessorRegister, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Professor).where(Professor.email == prof_data.email))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Email already registered")
        
    hashed_pwd = hash_password(prof_data.password)
    token = secrets.token_urlsafe(32)
    
    new_prof = Professor(
        name=prof_data.name,
        email=prof_data.email,
        password_hash=hashed_pwd,
        is_verified=False,
        verification_token=token
    )
    db.add(new_prof)
    await db.commit()
    await db.refresh(new_prof)
    
    verify_link = f"{settings.FRONTEND_URL}/professor/verify/{token}"
    background_tasks.add_task(send_verification_email, new_prof.email, new_prof.name, verify_link)
    
    return MessageResponse(message="Registration successful. Please check your email to verify your account.")

@router.get("/verify/{token}", response_model=MessageResponse)
async def verify_email(token: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Professor).where(Professor.verification_token == token))
    professor = result.scalars().first()
    
    if not professor:
        raise HTTPException(status_code=400, detail="Invalid verification token")
        
    professor.is_verified = True
    professor.verification_token = None
    db.add(professor)
    await db.commit()
    
    return MessageResponse(message="Email successfully verified. You can now log in.")

@router.post("/resend-verification", response_model=MessageResponse)
async def resend_verification(req: ForgotPasswordRequest, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Professor).where(Professor.email == req.email))
    professor = result.scalars().first()
    
    if not professor:
        return MessageResponse(message="If your email is registered, a new verification link has been sent.")
        
    if professor.is_verified:
        raise HTTPException(status_code=400, detail="Email is already verified.")
        
    token = secrets.token_urlsafe(32)
    professor.verification_token = token
    db.add(professor)
    await db.commit()
    
    verify_link = f"{settings.FRONTEND_URL}/professor/verify/{token}"
    background_tasks.add_task(send_verification_email, professor.email, professor.name, verify_link)
    
    return MessageResponse(message="If your email is registered, a new verification link has been sent.")

@router.post("/login", response_model=TokenResponse)
async def login(login_data: ProfessorLogin, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Professor).where(Professor.email == login_data.email))
    professor = result.scalars().first()
    
    if not professor or not verify_password(login_data.password, professor.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    if not professor.is_verified:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email not verified. Please check your inbox for the verification link."
        )
        
    access_token = create_access_token(data={"sub": str(professor.id)})
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/forgot-password", response_model=MessageResponse)
async def forgot_password(req: ForgotPasswordRequest, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Professor).where(Professor.email == req.email))
    professor = result.scalars().first()
    
    if professor:
        token = secrets.token_urlsafe(32)
        professor.reset_token = token
        professor.reset_token_expiry = datetime.utcnow() + timedelta(hours=1)
        db.add(professor)
        await db.commit()
        
        reset_link = f"{settings.FRONTEND_URL}/professor/reset-password/{token}"
        background_tasks.add_task(send_password_reset_email, professor.email, professor.name, reset_link)
        
    # Always return success to prevent email enumeration attacks
    return MessageResponse(message="If your email is registered, you will receive a password reset link shortly.")

@router.post("/reset-password", response_model=MessageResponse)
async def reset_password(req: ResetPasswordRequest, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Professor).where(
        Professor.reset_token == req.token,
        Professor.reset_token_expiry > datetime.utcnow()
    ))
    professor = result.scalars().first()
    
    if not professor:
        raise HTTPException(status_code=400, detail="Invalid or expired reset token")
        
    professor.password_hash = hash_password(req.new_password)
    professor.reset_token = None
    professor.reset_token_expiry = None
    db.add(professor)
    await db.commit()
    
    return MessageResponse(message="Password successfully reset. You can now log in with your new password.")

@router.get("/me", response_model=ProfessorResponse)
async def get_me(current_user: Professor = Depends(get_current_professor)):
    return current_user
