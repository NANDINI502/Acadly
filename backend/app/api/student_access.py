from fastapi import APIRouter, Depends, HTTPException, Body, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.middleware.auth import verify_student_token
from app.models.assignment import AssignmentRoster, Assignment, RosterStatus
from app.models.student import Student
from app.models.professor import Professor
from app.models.question import Question
from app.models.submission import Submission
from app.models.dispute import DisputeMessage, SenderType
from app.services.evaluator import evaluate_submission
from app.services.email_service import send_evaluation_email
from app.config import settings
from datetime import datetime
from uuid import UUID
from typing import Dict, Any, List

router = APIRouter()

@router.get("/verify/{token}")
async def verify_token(token: str, db: AsyncSession = Depends(get_db)):
    roster_entry: AssignmentRoster = await verify_student_token(token, db)
    
    res = await db.execute(select(Assignment).where(Assignment.id == roster_entry.assignment_id))
    assignment = res.scalars().first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
        
    prof_res = await db.execute(select(Professor).where(Professor.id == assignment.professor_id))
    prof = prof_res.scalars().first()
    
    student_res = await db.execute(select(Student).where(Student.id == roster_entry.student_id))
    student = student_res.scalars().first()

    # Get questions count
    q_res = await db.execute(select(Question).where(
        Question.assignment_id == assignment.id,
        Question.student_id == roster_entry.student_id
    ).order_by(Question.question_number))
    questions = q_res.scalars().all()

    return {
        "id": assignment.id,
        "title": assignment.subject,
        "subject": assignment.subject,
        "professorName": prof.name if prof else "Professor",
        "topics": assignment.topics,
        "deadline": assignment.deadline.isoformat() if assignment.deadline else None,
        "total_marks": assignment.total_marks,
        "num_questions": assignment.num_questions,
        "totalQuestions": len(questions) or assignment.num_questions,
        "student": {
            "name": student.name if student else "",
            "email": student.email if student else "",
            "roll_no": student.roll_no if student else ""
        },
        "roster_entry": {
            "status": roster_entry.status.value,
            "started_at": roster_entry.started_at.isoformat() if roster_entry.started_at else None,
            "submitted_at": roster_entry.submitted_at.isoformat() if roster_entry.submitted_at else None
        }
    }

@router.get("/{token}/questions")
async def get_student_questions(token: str, db: AsyncSession = Depends(get_db)):
    roster_entry: AssignmentRoster = await verify_student_token(token, db)
    
    if roster_entry.status == RosterStatus.pending:
        roster_entry.status = RosterStatus.in_progress
        roster_entry.started_at = datetime.utcnow()
        await db.commit()

    q_res = await db.execute(select(Question).where(
        Question.assignment_id == roster_entry.assignment_id,
        Question.student_id == roster_entry.student_id
    ).order_by(Question.question_number))
    questions = q_res.scalars().all()

    return [
        {
            "id": str(q.id),
            "questionNumber": q.question_number,
            "text": q.question_text,
            "points": q.marks,
            "marks": q.marks,
            "difficulty": q.difficulty.value if q.difficulty else "medium"
        }
        for q in questions
    ]

@router.post("/{token}/autosave")
async def autosave_answer(token: str, payload: Dict[str, Any] = Body(...), db: AsyncSession = Depends(get_db)):
    roster_entry: AssignmentRoster = await verify_student_token(token, db)
    
    question_id_raw = payload.get("questionId") or payload.get("question_id")
    answer_text = payload.get("answer") or payload.get("answer_draft") or ""
    
    if not question_id_raw:
        return {"status": "skipped", "message": "No questionId provided"}

    try:
        q_uuid = UUID(str(question_id_raw))
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid question UUID")

    res = await db.execute(select(Submission).where(
        Submission.question_id == q_uuid,
        Submission.student_id == roster_entry.student_id
    ))
    sub = res.scalars().first()
    if not sub:
        sub = Submission(
            question_id=q_uuid,
            student_id=roster_entry.student_id,
            answer_draft=answer_text
        )
        db.add(sub)
    else:
        sub.answer_draft = answer_text

    await db.commit()
    return {"status": "saved"}

@router.post("/{token}/submit")
async def submit_student_assignment(token: str, background_tasks: BackgroundTasks, db: AsyncSession = Depends(get_db)):
    roster_entry: AssignmentRoster = await verify_student_token(token, db)
    
    roster_entry.status = RosterStatus.submitted
    roster_entry.submitted_at = datetime.utcnow()
    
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
            sub = Submission(
                question_id=q.id,
                student_id=roster_entry.student_id,
                answer_draft="",
                answer_text=""
            )
            db.add(sub)
            await db.commit()
            await db.refresh(sub)
        else:
            sub.answer_text = sub.answer_draft or ""
            sub.submitted_at = datetime.utcnow()
            await db.commit()
            await db.refresh(sub)

        # Run AI evaluation synchronously so results are immediately available
        await evaluate_submission(sub, q, db)

    # Compute final scores for email
    total_score = 0
    max_score = sum(q.marks for q in questions)
    for q in questions:
        s_res = await db.execute(select(Submission).where(Submission.question_id == q.id, Submission.student_id == roster_entry.student_id))
        sub = s_res.scalars().first()
        if sub and sub.ai_score is not None:
            total_score += sub.ai_score

    await db.commit()

    student_res = await db.execute(select(Student).where(Student.id == roster_entry.student_id))
    student = student_res.scalars().first()
    assign_res = await db.execute(select(Assignment).where(Assignment.id == roster_entry.assignment_id))
    assignment = assign_res.scalars().first()

    if student and assignment:
        results_link = f"{settings.FRONTEND_URL}/a/{token}/results"
        background_tasks.add_task(
            send_evaluation_email,
            student_email=student.email,
            student_name=student.name,
            assignment_title=assignment.subject,
            score=total_score,
            max_score=max_score,
            results_link=results_link
        )

    return {"status": "submitted", "message": "Assignment submitted and evaluated successfully."}

@router.get("/{token}/results")
async def get_student_results(token: str, db: AsyncSession = Depends(get_db)):
    roster_entry: AssignmentRoster = await verify_student_token(token, db)
    
    q_res = await db.execute(select(Question).where(
        Question.assignment_id == roster_entry.assignment_id,
        Question.student_id == roster_entry.student_id
    ).order_by(Question.question_number))
    questions = q_res.scalars().all()

    total_score = 0
    max_total_score = 0
    answers = []

    for q in questions:
        max_total_score += q.marks
        s_res = await db.execute(select(Submission).where(
            Submission.question_id == q.id,
            Submission.student_id == roster_entry.student_id
        ))
        sub = s_res.scalars().first()
        
        q_score = sub.ai_score if (sub and sub.ai_score is not None) else 0
        total_score += q_score
        
        answers.append({
            "questionId": str(q.id),
            "text": q.question_text,
            "providedAnswer": sub.answer_text if (sub and sub.answer_text) else (sub.answer_draft if sub else ""),
            "score": q_score,
            "maxScore": q.marks,
            "feedback": sub.ai_reasoning if (sub and sub.ai_reasoning) else "Evaluation complete.",
            "conceptualGaps": sub.conceptual_gaps if (sub and sub.conceptual_gaps) else [],
            "proofChunks": sub.evaluation_chunks if (sub and sub.evaluation_chunks) else (q.source_chunks or []),
            "idealAnswer": q.ideal_answer
        })

    return {
        "totalScore": total_score,
        "maxTotalScore": max_total_score,
        "status": roster_entry.status.value,
        "answers": answers
    }

@router.post("/{token}/dispute")
async def student_dispute(token: str, payload: Dict[str, Any] = Body(...), db: AsyncSession = Depends(get_db)):
    roster_entry: AssignmentRoster = await verify_student_token(token, db)
    q_id_raw = payload.get("questionId")
    content = payload.get("content", "")
    
    if not q_id_raw or not content:
        raise HTTPException(status_code=400, detail="questionId and content are required")

    q_uuid = UUID(str(q_id_raw))
    s_res = await db.execute(select(Submission).where(
        Submission.question_id == q_uuid,
        Submission.student_id == roster_entry.student_id
    ))
    sub = s_res.scalars().first()
    if not sub:
        raise HTTPException(status_code=404, detail="Submission not found")

    sub.is_disputed = True
    msg = DisputeMessage(
        submission_id=sub.id,
        sender=SenderType.student,
        message_text=content
    )
    db.add(msg)
    await db.commit()
    return {"status": "sent"}

@router.get("/{token}/dispute/{question_id}")
async def get_dispute_for_student(token: str, question_id: str, db: AsyncSession = Depends(get_db)):
    roster_entry: AssignmentRoster = await verify_student_token(token, db)
    q_uuid = UUID(question_id)
    
    s_res = await db.execute(select(Submission).where(
        Submission.question_id == q_uuid,
        Submission.student_id == roster_entry.student_id
    ))
    sub = s_res.scalars().first()
    if not sub:
        return {"status": "open", "messages": []}

    m_res = await db.execute(select(DisputeMessage).where(
        DisputeMessage.submission_id == sub.id
    ).order_by(DisputeMessage.created_at))
    messages = m_res.scalars().all()

    return {
        "status": "open" if sub.is_disputed else "closed",
        "messages": [
            {
                "id": str(m.id),
                "sender": m.sender.value,
                "content": m.message_text,
                "timestamp": m.created_at.isoformat()
            }
            for m in messages
        ]
    }

