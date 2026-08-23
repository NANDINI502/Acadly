from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.submission import Submission
from app.models.dispute import DisputeMessage, SenderType
from app.schemas.dispute import DisputeCreate, DisputeThreadResponse
from app.services.dispute_handler import handle_dispute
from uuid import UUID

router = APIRouter()

@router.post("/{submission_id}")
async def create_dispute(submission_id: UUID, payload: DisputeCreate, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Submission).where(Submission.id == submission_id))
    submission = res.scalars().first()
    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")
        
    submission.is_disputed = True
    
    msg = DisputeMessage(
        submission_id=submission_id,
        sender=SenderType.student,
        message_text=payload.message_text
    )
    db.add(msg)
    await db.commit()
    
    background_tasks.add_task(handle_dispute, submission=submission, student_message=payload.message_text, db=db)
    
    return {"status": "Dispute sent"}

@router.get("/{submission_id}", response_model=DisputeThreadResponse)
async def get_dispute_thread(submission_id: UUID, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(DisputeMessage).where(DisputeMessage.submission_id == submission_id).order_by(DisputeMessage.created_at))
    messages = res.scalars().all()
    return {"submission_id": submission_id, "messages": messages}
