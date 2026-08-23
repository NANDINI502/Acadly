import uuid
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, DateTime, ForeignKey, Integer, Boolean, UniqueConstraint, JSON

from app.database import Base
from datetime import datetime

class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    question_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("questions.id"))
    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("students.id"))
    answer_draft: Mapped[str | None] = mapped_column(String, nullable=True)
    answer_text: Mapped[str | None] = mapped_column(String, nullable=True)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    
    ai_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ai_max_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ai_reasoning: Mapped[str | None] = mapped_column(String, nullable=True)
    conceptual_gaps: Mapped[list | dict | None] = mapped_column(JSON, nullable=True)
    evaluation_chunks: Mapped[list | dict | None] = mapped_column(JSON, nullable=True)
    
    is_disputed: Mapped[bool] = mapped_column(Boolean, default=False)
    revised_score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    revised_reasoning: Mapped[str | None] = mapped_column(String, nullable=True)

    __table_args__ = (UniqueConstraint("question_id", "student_id", name="_question_student_uc"),)
