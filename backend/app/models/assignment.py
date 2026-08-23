import uuid
from datetime import datetime
import enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, DateTime, ForeignKey, Boolean, Integer, Enum, UniqueConstraint, JSON

from app.database import Base

class ResultsReleaseMode(enum.Enum):
    immediate = "immediate"
    after_deadline = "after_deadline"

class RosterStatus(enum.Enum):
    pending = "pending"
    in_progress = "in_progress"
    submitted = "submitted"
    graded = "graded"

class Assignment(Base):
    __tablename__ = "assignments"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    professor_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("professors.id"))
    subject: Mapped[str] = mapped_column(String, default="DAA")
    topics: Mapped[list | dict] = mapped_column(JSON)
    num_questions: Mapped[int] = mapped_column(Integer)
    total_marks: Mapped[int] = mapped_column(Integer)
    marks_distribution: Mapped[list | dict | None] = mapped_column(JSON, nullable=True)
    difficulty_mix: Mapped[list | dict | None] = mapped_column(JSON, nullable=True)
    deadline: Mapped[datetime] = mapped_column(DateTime)
    results_release_mode: Mapped[ResultsReleaseMode] = mapped_column(Enum(ResultsReleaseMode), default=ResultsReleaseMode.after_deadline)
    results_released: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

class AssignmentRoster(Base):
    __tablename__ = "assignment_rosters"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    assignment_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("assignments.id"))
    student_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("students.id"))
    access_token: Mapped[str] = mapped_column(String, unique=True, index=True)
    token_expires_at: Mapped[datetime] = mapped_column(DateTime)
    status: Mapped[RosterStatus] = mapped_column(Enum(RosterStatus), default=RosterStatus.pending)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    __table_args__ = (UniqueConstraint("assignment_id", "student_id", name="_assignment_student_uc"),)
