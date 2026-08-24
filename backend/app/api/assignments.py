from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from app.database import get_db
from app.models.professor import Professor
from app.models.student import Student
from app.models.assignment import Assignment, AssignmentRoster
from app.models.submission import Submission
from app.schemas.assignment import AssignmentResponse, AssignmentListResponse, AssignmentDetailResponse, AssignmentCreate, RosterEntry
from app.middleware.auth import get_current_professor
from app.services.roster_parser import parse_roster_file
from app.services.auth_service import generate_student_token
from app.services.email_service import send_bulk_assignment_emails
from app.services.question_generator import generate_questions_for_student
from datetime import datetime, timedelta
from app.config import settings
import json
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("", response_model=AssignmentResponse)
async def create_assignment(
    background_tasks: BackgroundTasks,
    file: Optional[UploadFile] = File(None),
    assignment_data: str = Form(...),
    current_prof: Professor = Depends(get_current_professor),
    db: AsyncSession = Depends(get_db)
):
    try:
        data_dict = json.loads(assignment_data)
        assign_in = AssignmentCreate(**data_dict)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid assignment data: {e}")

    roster_entries: List[RosterEntry] = []
    if file and file.filename:
        try:
            roster_entries = await parse_roster_file(file)
        except Exception as e:
            logger.error(f"Error parsing uploaded roster file: {e}")
            raise

    # If no file uploaded or no entries parsed, provide default demo students so professor can test immediately
    if not roster_entries:
        roster_entries = [
            RosterEntry(name="Alex Johnson", email="alex.johnson@student.edu", roll_no="CS2026-001"),
            RosterEntry(name="Samira Khan", email="samira.khan@student.edu", roll_no="CS2026-002"),
            RosterEntry(name="David Lee", email="david.lee@student.edu", roll_no="CS2026-003")
        ]
    
    new_assignment = Assignment(
        professor_id=current_prof.id,
        subject=assign_in.subject or "Design and Analysis of Algorithms",
        topics=assign_in.topics if assign_in.topics else ["Dynamic Programming", "Greedy Algorithms"],
        num_questions=assign_in.num_questions or 3,
        total_marks=assign_in.total_marks or 50,
        marks_distribution=assign_in.marks_distribution,
        difficulty_mix=assign_in.difficulty_mix,
        deadline=assign_in.deadline.replace(tzinfo=None) if assign_in.deadline else datetime.utcnow() + timedelta(days=7),
        results_release_mode=assign_in.results_release_mode
    )
    db.add(new_assignment)
    await db.commit()
    await db.refresh(new_assignment)
    
    token_expiry = new_assignment.deadline + timedelta(days=14)
    first_token = None
    bulk_emails_data = []
    
    for entry in roster_entries:
        res = await db.execute(select(Student).where(Student.email == entry.email))
        student = res.scalars().first()
        if not student:
            student = Student(name=entry.name, email=entry.email, roll_no=entry.roll_no)
            db.add(student)
            await db.commit()
            await db.refresh(student)
            
        token = generate_student_token()
        if not first_token:
            first_token = token
            
        roster_item = AssignmentRoster(
            assignment_id=new_assignment.id,
            student_id=student.id,
            access_token=token,
            token_expires_at=token_expiry
        )
        db.add(roster_item)
        await db.commit()
        await db.refresh(roster_item)
        
        # Generate questions directly
        await generate_questions_for_student(
            assignment=new_assignment,
            student=student,
            db=db
        )
        
        # Optionally send notification email
        access_link = f"{settings.FRONTEND_URL}/a/{token}"
        bulk_emails_data.append({
            "student_email": student.email,
            "student_name": student.name,
            "assignment_topic": ", ".join(new_assignment.topics),
            "access_link": access_link,
            "deadline": str(new_assignment.deadline)
        })

    if bulk_emails_data:
        background_tasks.add_task(send_bulk_assignment_emails, bulk_emails_data)

    resp = AssignmentResponse(
        id=new_assignment.id,
        professor_id=new_assignment.professor_id,
        subject=new_assignment.subject,
        title=new_assignment.subject,
        num_questions=new_assignment.num_questions,
        total_marks=new_assignment.total_marks,
        deadline=new_assignment.deadline,
        results_release_mode=new_assignment.results_release_mode,
        results_released=new_assignment.results_released,
        created_at=new_assignment.created_at,
        inviteToken=first_token,
        submissionCount=0
    )
    return resp

@router.get("", response_model=List[AssignmentListResponse])
async def list_assignments(current_prof: Professor = Depends(get_current_professor), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Assignment).where(Assignment.professor_id == current_prof.id).order_by(Assignment.created_at.desc()))
    assignments = res.scalars().all()
    
    result_list = []
    for a in assignments:
        # Get first token and submission count
        roster_res = await db.execute(select(AssignmentRoster).where(AssignmentRoster.assignment_id == a.id))
        rosters = roster_res.scalars().all()
        
        submitted_count = sum(1 for r in rosters if r.status.value in ["submitted", "graded"])
        token = rosters[0].access_token if rosters else None
        
        result_list.append(AssignmentListResponse(
            id=a.id,
            professor_id=a.professor_id,
            subject=a.subject,
            title=a.subject,
            num_questions=a.num_questions,
            total_marks=a.total_marks,
            deadline=a.deadline,
            results_release_mode=a.results_release_mode,
            results_released=a.results_released,
            created_at=a.created_at,
            inviteToken=token,
            submissionCount=submitted_count
        ))
        
    return result_list

from uuid import UUID

@router.get("/{id}", response_model=AssignmentDetailResponse)
async def get_assignment(id: UUID, current_prof: Professor = Depends(get_current_professor), db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Assignment).where(Assignment.id == id, Assignment.professor_id == current_prof.id))
    assignment = res.scalars().first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
        
    roster_res = await db.execute(select(AssignmentRoster).where(AssignmentRoster.assignment_id == assignment.id))
    rosters = roster_res.scalars().all()
    first_token = rosters[0].access_token if rosters else None
    submitted_count = sum(1 for r in rosters if r.status.value in ["submitted", "graded"])

    return AssignmentDetailResponse(
        id=assignment.id,
        professor_id=assignment.professor_id,
        subject=assignment.subject,
        title=assignment.subject,
        topics=assignment.topics,
        num_questions=assignment.num_questions,
        total_marks=assignment.total_marks,
        marks_distribution=assignment.marks_distribution,
        difficulty_mix=assignment.difficulty_mix,
        deadline=assignment.deadline,
        results_release_mode=assignment.results_release_mode,
        results_released=assignment.results_released,
        created_at=assignment.created_at,
        inviteToken=first_token,
        submissionCount=submitted_count
    )

