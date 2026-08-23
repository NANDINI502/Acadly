import uuid
from datetime import datetime
import enum
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, DateTime, ForeignKey, Integer, Enum, JSON

from app.database import Base

class DifficultyLevel(enum.Enum):
    easy = "easy"
    medium = "medium"
    hard = "hard"

class Question(Base):
    __tablename__ = "questions"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    assignment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assignments.id"))
    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("students.id"))
    question_number: Mapped[int] = mapped_column(Integer)
    question_text: Mapped[str] = mapped_column(String)
    marks: Mapped[int] = mapped_column(Integer)
    difficulty: Mapped[DifficultyLevel] = mapped_column(Enum(DifficultyLevel))
    rubric_internal: Mapped[str] = mapped_column(String)
    ideal_answer: Mapped[str] = mapped_column(String)
    source_chunks: Mapped[list | dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
