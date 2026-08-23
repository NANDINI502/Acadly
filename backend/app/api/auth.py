from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.professor import Professor
from app.schemas.auth import ProfessorRegister, ProfessorLogin, ProfessorResponse, TokenResponse
from app.services.auth_service import hash_password, verify_password, create_access_token
from app.middleware.auth import get_current_professor

router = APIRouter()

@router.post("/register", response_model=ProfessorResponse, status_code=status.HTTP_201_CREATED)
async def register(prof_data: ProfessorRegister, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Professor).where(Professor.email == prof_data.email))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Email already registered")
        
    hashed_pwd = hash_password(prof_data.password)
    new_prof = Professor(
        name=prof_data.name,
        email=prof_data.email,
        password_hash=hashed_pwd
    )
    db.add(new_prof)
    await db.commit()
    await db.refresh(new_prof)
    return new_prof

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
        
    access_token = create_access_token(data={"sub": str(professor.id)})
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=ProfessorResponse)
async def get_me(current_user: Professor = Depends(get_current_professor)):
    return current_user
