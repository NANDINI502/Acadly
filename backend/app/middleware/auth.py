from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.config import settings
from app.database import get_db
from app.models.professor import Professor
from app.models.assignment import AssignmentRoster
from datetime import datetime

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/auth/login")

async def get_current_professor(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        professor_id: str = payload.get("sub")
        if professor_id is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception

    import uuid
    try:
        prof_uuid = uuid.UUID(professor_id)
    except ValueError:
        raise credentials_exception

    result = await db.execute(select(Professor).where(Professor.id == prof_uuid))
    professor = result.scalars().first()
    if professor is None:
        raise credentials_exception
    return professor

async def verify_student_token(token: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(AssignmentRoster).where(AssignmentRoster.access_token == token))
    roster_entry = result.scalars().first()
    
    if not roster_entry:
        raise HTTPException(status_code=404, detail="Invalid access token")
        
    if roster_entry.token_expires_at < datetime.utcnow():
        raise HTTPException(status_code=403, detail="Access token expired")
        
    return roster_entry
