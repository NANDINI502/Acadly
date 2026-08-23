from pydantic import BaseModel
from uuid import UUID
from typing import Optional, List, Dict, Any
from datetime import datetime

class AutosaveRequest(BaseModel):
    answer_draft: str

class SubmitRequest(BaseModel):
    answer_text: str

class SubmissionResponse(BaseModel):
    id: UUID
    question_id: UUID
    student_id: UUID
    answer_text: Optional[str] = None
    submitted_at: Optional[datetime] = None
    ai_score: Optional[int] = None
    ai_max_score: Optional[int] = None
    ai_reasoning: Optional[str] = None
    conceptual_gaps: Optional[List[str]] = None
    is_disputed: bool
    revised_score: Optional[int] = None
    revised_reasoning: Optional[str] = None

class StudentResultsResponse(BaseModel):
    assignment_id: UUID
    student_id: UUID
    total_score: int
    max_total_score: int
    submissions: List[SubmissionResponse]
