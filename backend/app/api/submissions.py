from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.middleware.auth import verify_student_token
from app.models.assignment import AssignmentRoster, RosterStatus, Assignment
from app.models.submission import Submission
from app.models.question import Question
from app.schemas.submission import AutosaveRequest, SubmitRequest, SubmissionResponse, StudentResultsResponse
from app.services.evaluator import evaluate_submission
from datetime import datetime
from uuid import UUID

router = APIRouter()

@router.put("/autosave/{token}")
async def autosave(token: str, question_id: UUID, payload: AutosaveRequest, db: AsyncSession = Depends(get_db)):
    roster_entry: AssignmentRoster = await verify_student_token(token, db)
    
    if roster_entry.status != RosterStatus.in_progress:
        raise HTTPException(status_code=400, detail="Assignment is not in progress")
        
    res = await db.execute(select(Submission).where(
        Submission.question_id == question_id,
        Submission.student_id == roster_entry.student_id
    ))
    submission = res.scalars().first()
    
    if not submission:
        submission = Submission(
            question_id=question_id,
            student_id=roster_entry.student_id,
            answer_draft=payload.answer_draft
        )
        db.add(submission)
    else:
        submission.answer_draft = payload.answer_draft
        
    await db.commit()
    return {"status": "saved"}

@router.post("/submit/{token}")
async def submit_assignment(token: str, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    roster_entry: AssignmentRoster = await verify_student_token(token, db)
    
    if roster_entry.status != RosterStatus.in_progress:
        raise HTTPException(status_code=400, detail="Cannot submit. Invalid status.")
        
    roster_entry.status = RosterStatus.submitted
    roster_entry.submitted_at = datetime.utcnow()
    
    # Process all drafts into final text and trigger eval
    q_res = await db.execute(select(Question).where(
        Question.assignment_id == roster_entry.assignment_id,
        Question.student_id == roster_entry.student_id
    ))
    questions = q_res.scalars().all()
    
    for q in questions:
        s_res = await db.execute(select(Submission).where(
            Submission.question_id == q.id,
            Submission.student_id == roster_entry.student_id
        ))
        sub = s_res.scalars().first()
        if not sub:
            sub = Submission(question_id=q.id, student_id=roster_entry.student_id)
            db.add(sub)
        
        sub.answer_text = sub.answer_draft or ""
        sub.submitted_at = datetime.utcnow()
        await db.commit()
        
        background_tasks.add_task(evaluate_submission, submission=sub, question=q, db=db)
        
    await db.commit()
    return {"status": "submitted"}
