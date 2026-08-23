from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import List, Dict, Any, Optional
from app.models.assignment import ResultsReleaseMode, RosterStatus

class AssignmentCreate(BaseModel):
    subject: str = "DAA"
    topics: List[str]
    num_questions: int
    total_marks: int
    marks_distribution: Optional[Dict[str, int]] = None
    difficulty_mix: Optional[Dict[str, int]] = None
    deadline: datetime
    results_release_mode: ResultsReleaseMode = ResultsReleaseMode.after_deadline

class AssignmentResponse(BaseModel):
    id: UUID
    professor_id: UUID
    subject: str
    title: Optional[str] = None
    num_questions: int
    total_marks: int
    deadline: datetime
    results_release_mode: ResultsReleaseMode
    results_released: bool
    created_at: datetime
    inviteToken: Optional[str] = None
    submissionCount: Optional[int] = 0

class AssignmentListResponse(AssignmentResponse):
    pass

class RosterEntry(BaseModel):
    name: str
    email: str
    roll_no: str

class AssignmentDetailResponse(AssignmentResponse):
    topics: List[str]
    marks_distribution: Optional[Dict[str, int]] = None
    difficulty_mix: Optional[Dict[str, int]] = None

