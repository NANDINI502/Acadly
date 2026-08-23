import uuid
from datetime import datetime
import enum
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, DateTime, ForeignKey, Integer, Enum
from app.database import Base

class SenderType(enum.Enum):
    student = "student"
    ai = "ai"

class DisputeMessage(Base):
    __tablename__ = "dispute_messages"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    submission_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("submissions.id"))
    sender: Mapped[SenderType] = mapped_column(Enum(SenderType))
    message_text: Mapped[str] = mapped_column(String)
    score_change: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
