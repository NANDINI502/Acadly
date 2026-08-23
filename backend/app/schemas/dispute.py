from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import List, Optional
from app.models.dispute import SenderType

class DisputeCreate(BaseModel):
    message_text: str

class DisputeMessageResponse(BaseModel):
    id: UUID
    submission_id: UUID
    sender: SenderType
    message_text: str
    score_change: Optional[int] = None
    created_at: datetime

class DisputeThreadResponse(BaseModel):
    submission_id: UUID
    messages: List[DisputeMessageResponse]
