from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    role = Column(String(32), nullable=False)
    phone = Column(String(32), unique=True, index=True, nullable=True)
    email = Column(String(255), unique=True, index=True, nullable=True)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)

    students = relationship("Student", back_populates="user")
    audit_logs = relationship("AuditLog", back_populates="user")


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    fio = Column(String(255), nullable=False)
    birth_year = Column(Integer, nullable=True)
    gender = Column(String(10), nullable=True)
    region = Column(String(100), nullable=True)
    school = Column(String(255), nullable=True)
    school_class = Column(String(10), nullable=True)

    user = relationship("User", back_populates="students")
    consents = relationship("Consent", back_populates="student")
    sessions = relationship("AssessmentSession", back_populates="student")
    trainings = relationship("TrainingSession", back_populates="student")
    career_recommendations = relationship(
        "CareerRecommendation", back_populates="student"
    )


class Consent(Base):
    __tablename__ = "consents"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    consent_type = Column(String(50), nullable=False)
    signed_at = Column(DateTime, default=datetime.utcnow)

    student = relationship("Student", back_populates="consents")


class Assessment(Base):
    __tablename__ = "assessments"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String(50), nullable=False)
    version = Column(String(20), nullable=False)
    language = Column(String(10), nullable=False, default="uz")
    json_schema = Column(JSON, nullable=False)
    scoring_rules = Column(JSON, nullable=False)

    sessions = relationship("AssessmentSession", back_populates="assessment")


class AssessmentSession(Base):
    __tablename__ = "assessment_sessions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    assessment_id = Column(Integer, ForeignKey("assessments.id"), nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow)
    finished_at = Column(DateTime, nullable=True)
    status = Column(String(20), default="in_progress")

    student = relationship("Student", back_populates="sessions")
    assessment = relationship("Assessment", back_populates="sessions")
    answers = relationship("Answer", back_populates="session")
    scores = relationship("Score", back_populates="session")


class Answer(Base):
    __tablename__ = "answers"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("assessment_sessions.id"), nullable=False)
    question_id = Column(String(50), nullable=False)
    answer_value = Column(Float, nullable=False)

    session = relationship("AssessmentSession", back_populates="answers")


class Score(Base):
    __tablename__ = "scores"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("assessment_sessions.id"), nullable=False)
    scale_code = Column(String(50), nullable=False)
    raw = Column(Float, nullable=False)
    t_score = Column(Float, nullable=True)
    percentile = Column(Float, nullable=True)

    session = relationship("AssessmentSession", back_populates="scores")


class CareerRecommendation(Base):
    __tablename__ = "career_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    top_list = Column(JSON, nullable=False)
    explanation = Column(Text, nullable=True)

    student = relationship("Student", back_populates="career_recommendations")


class Training(Base):
    __tablename__ = "trainings"

    id = Column(Integer, primary_key=True, index=True)
    program_code = Column(String(50), nullable=False)
    steps = Column(JSON, nullable=False)
    duration_weeks = Column(Integer, nullable=True)

    sessions = relationship("TrainingSession", back_populates="training")


class TrainingSession(Base):
    __tablename__ = "training_sessions"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    training_id = Column(Integer, ForeignKey("trainings.id"), nullable=False)
    step_no = Column(Integer, nullable=False)
    status = Column(String(20), default="planned")
    notes = Column(Text, nullable=True)

    student = relationship("Student", back_populates="trainings")
    training = relationship("Training", back_populates="sessions")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    entity = Column(String(100), nullable=False)
    entity_id = Column(Integer, nullable=True)
    ip = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="audit_logs")




