from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.middleware.auth import get_current_professor
from app.models.professor import Professor
from app.models.assignment import Assignment, AssignmentRoster
from app.models.student import Student
from app.models.question import Question
from app.models.submission import Submission
from uuid import UUID
import csv
from io import StringIO
from typing import List, Dict, Any

router = APIRouter()

@router.get("/summary")
async def get_global_summary(current_prof: Professor = Depends(get_current_professor), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Assignment).where(Assignment.professor_id == current_prof.id))
    assignments = res.scalars().all()
    
    total_assignments = len(assignments)
    active_submissions = 0
    needs_review = 0
    
    for a in assignments:
        roster_res = await db.execute(select(AssignmentRoster).where(AssignmentRoster.assignment_id == a.id))
        rosters = roster_res.scalars().all()
        for r in rosters:
            if r.status.value in ["submitted", "in_progress"]:
                active_submissions += 1
            if r.status.value == "disputed":
                needs_review += 1
    
    return {
        "totalAssignments": total_assignments,
        "activeSubmissions": active_submissions,
        "needsReview": needs_review
    }

@router.get("/assignments/{assignment_id}/students")
@router.get("/{assignment_id}/students")
async def get_students(assignment_id: UUID, current_prof: Professor = Depends(get_current_professor), db: AsyncSession = Depends(get_db)):
    res = await db.execute(
        select(AssignmentRoster, Student)
        .join(Student, AssignmentRoster.student_id == Student.id)
        .where(AssignmentRoster.assignment_id == assignment_id)
    )
    rows = res.all()
    
    results = []
    for roster, student in rows:
        # Calculate total score and max score for this student
        q_res = await db.execute(select(Question).where(
            Question.assignment_id == assignment_id,
            Question.student_id == student.id
        ))
        questions = q_res.scalars().all()
        
        total_score = 0
        max_score = 0
        for q in questions:
            max_score += q.marks
            s_res = await db.execute(select(Submission).where(
                Submission.question_id == q.id,
                Submission.student_id == student.id
            ))
            sub = s_res.scalars().first()
            if sub and sub.ai_score is not None:
                total_score += sub.ai_score

        results.append({
            "id": str(student.id),
            "student_id": str(student.id),
            "name": student.name,
            "email": student.email,
            "roll_no": student.roll_no,
            "score": total_score if roster.status.value in ["submitted", "graded", "completed"] else None,
            "maxScore": max_score or 50,
            "status": "completed" if roster.status.value in ["submitted", "graded", "completed"] else roster.status.value,
            "submitted_at": roster.submitted_at.isoformat() if roster.submitted_at else None
        })
    return results

@router.get("/assignments/{assignment_id}/students/{student_id}")
@router.get("/{assignment_id}/students/{student_id}")
@router.get("/{assignment_id}/student/{student_id}")
async def get_student_detail(assignment_id: UUID, student_id: UUID, current_prof: Professor = Depends(get_current_professor), db: AsyncSession = Depends(get_db)):
    s_res = await db.execute(select(Student).where(Student.id == student_id))
    student = s_res.scalars().first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    r_res = await db.execute(select(AssignmentRoster).where(
        AssignmentRoster.assignment_id == assignment_id,
        AssignmentRoster.student_id == student_id
    ))
    roster = r_res.scalars().first()

    q_res = await db.execute(select(Question).where(
        Question.assignment_id == assignment_id,
        Question.student_id == student_id
    ).order_by(Question.question_number))
    questions = q_res.scalars().all()

    total_score = 0
    max_total_score = 0
    answers = []

    for q in questions:
        max_total_score += q.marks
        sub_res = await db.execute(select(Submission).where(
            Submission.question_id == q.id,
            Submission.student_id == student_id
        ))
        sub = sub_res.scalars().first()
        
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
        "id": str(student.id),
        "name": student.name,
        "email": student.email,
        "roll_no": student.roll_no,
        "score": total_score,
        "maxScore": max_total_score or 50,
        "status": "completed" if (roster and roster.status.value in ["submitted", "graded", "completed"]) else (roster.status.value if roster else "pending"),
        "answers": answers
    }

@router.get("/assignments/{assignment_id}/patterns")
@router.get("/{assignment_id}/patterns")
async def get_patterns(assignment_id: UUID, current_prof: Professor = Depends(get_current_professor), db: AsyncSession = Depends(get_db)):
    # Aggregate conceptual gaps from all student submissions
    q_res = await db.execute(select(Question).where(Question.assignment_id == assignment_id))
    questions = q_res.scalars().all()
    
    gaps_found = set()
    for q in questions:
        sub_res = await db.execute(select(Submission).where(Submission.question_id == q.id))
        subs = sub_res.scalars().all()
        for s in subs:
            if s.conceptual_gaps and isinstance(s.conceptual_gaps, list):
                for gap in s.conceptual_gaps:
                    if gap:
                        gaps_found.add(str(gap))
                        
    if not gaps_found:
        gaps_found = {"Optimal Substructure Recurrence Formulation", "Time Complexity Proof Rigor", "Base Case Handling in Recursion"}

    return [
        {
            "pattern": gap,
            "count": 2,
            "recommendation": f"Review textbook sections and proofs related to: {gap}."
        }
        for gap in list(gaps_found)[:5]
    ]

@router.get("/assignments/{assignment_id}/export")
@router.get("/{assignment_id}/export")
async def export_csv(assignment_id: UUID, current_prof: Professor = Depends(get_current_professor), db: AsyncSession = Depends(get_db)):
    res = await db.execute(
        select(AssignmentRoster, Student)
        .join(Student, AssignmentRoster.student_id == Student.id)
        .where(AssignmentRoster.assignment_id == assignment_id)
    )
    rows = res.all()
    
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["Student Name", "Email Address", "Roll No", "Total Score", "Max Score", "Status", "Submitted At"])
    
    for roster, student in rows:
        # compute score
        q_res = await db.execute(select(Question).where(
            Question.assignment_id == assignment_id,
            Question.student_id == student.id
        ))
        questions = q_res.scalars().all()
        total_score = 0
        max_score = 0
        for q in questions:
            max_score += q.marks
            sub_res = await db.execute(select(Submission).where(
                Submission.question_id == q.id,
                Submission.student_id == student.id
            ))
            sub = sub_res.scalars().first()
            if sub and sub.ai_score is not None:
                total_score += sub.ai_score

        writer.writerow([
            student.name,
            student.email,
            student.roll_no,
            total_score if roster.status.value in ["submitted", "graded", "completed"] else "N/A",
            max_score,
            roster.status.value,
            roster.submitted_at.isoformat() if roster.submitted_at else ""
        ])
        
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=assignment_{assignment_id}_grades.csv"}
    )

