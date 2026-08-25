from datetime import datetime

from sqlalchemy import (
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nim: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)

    submissions: Mapped[list["Submission"]] = relationship(
        back_populates="student"
    )


class Meeting(Base):
    __tablename__ = "meetings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    number: Mapped[int] = mapped_column(Integer, unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(150), nullable=False)

    assignment_spec: Mapped["AssignmentSpec | None"] = relationship(
        back_populates="meeting",
        uselist=False,
    )

    submissions: Mapped[list["Submission"]] = relationship(
        back_populates="meeting"
    )


class AssignmentSpec(Base):
    __tablename__ = "assignment_specs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    meeting_id: Mapped[int] = mapped_column(
        ForeignKey("meetings.id"),
        unique=True,
        nullable=False,
    )

    question: Mapped[str] = mapped_column(Text, nullable=False)
    instructions: Mapped[str | None] = mapped_column(Text)
    expected_answer: Mapped[str | None] = mapped_column(Text)
    rubric: Mapped[str | None] = mapped_column(Text)

    meeting: Mapped["Meeting"] = relationship(
        back_populates="assignment_spec"
    )


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id"),
        nullable=False,
    )

    meeting_id: Mapped[int] = mapped_column(
        ForeignKey("meetings.id"),
        nullable=False,
    )

    submitted_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str] = mapped_column(
        String(50),
        default="pending",
        nullable=False,
    )

    student: Mapped["Student"] = relationship(
        back_populates="submissions"
    )

    meeting: Mapped["Meeting"] = relationship(
        back_populates="submissions"
    )

    files: Mapped[list["SubmissionFile"]] = relationship(
        back_populates="submission",
        cascade="all, delete-orphan",
    )

    evaluations: Mapped[list["Evaluation"]] = relationship(
        back_populates="submission",
        cascade="all, delete-orphan",
    )


class SubmissionFile(Base):
    __tablename__ = "submission_files"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    submission_id: Mapped[int] = mapped_column(
        ForeignKey("submissions.id"),
        nullable=False,
    )

    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    drive_file_id: Mapped[str | None] = mapped_column(String(255))
    local_path: Mapped[str | None] = mapped_column(String(500))
    file_type: Mapped[str | None] = mapped_column(String(100))

    submission: Mapped["Submission"] = relationship(
        back_populates="files"
    )


class Evaluation(Base):
    __tablename__ = "evaluations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    submission_id: Mapped[int] = mapped_column(
        ForeignKey("submissions.id"),
        nullable=False,
    )

    score: Mapped[float] = mapped_column(Float, nullable=False)
    feedback: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(
        String(50),
        default="needs_review",
        nullable=False,
    )

    evaluated_at: Mapped[datetime | None] = mapped_column(DateTime)

    submission: Mapped["Submission"] = relationship(
        back_populates="evaluations"
    )

    grade: Mapped["Grade | None"] = relationship(
        back_populates="evaluation",
        uselist=False,
    )


class Grade(Base):
    __tablename__ = "grades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    evaluation_id: Mapped[int] = mapped_column(
        ForeignKey("evaluations.id"),
        unique=True,
        nullable=False,
    )

    final_score: Mapped[float] = mapped_column(Float, nullable=False)
    reviewer_note: Mapped[str | None] = mapped_column(Text)
    reviewed_at: Mapped[datetime | None] = mapped_column(DateTime)

    evaluation: Mapped["Evaluation"] = relationship(
        back_populates="grade"
    )