from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    role: str
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    is_active: bool = True


class UserCreate(UserBase):
    password: str


class UserRead(UserBase):
    id: int

    class Config:
        model_config = {"from_attributes": True} # <--- Yangi uslub


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class StudentBase(BaseModel):
    fio: str
    birth_year: Optional[int] = None
    gender: Optional[str] = None
    region: Optional[str] = None
    school: Optional[str] = None
    school_class: Optional[str] = None


class StudentCreate(StudentBase):
    user_id: Optional[int] = None


class StudentRead(StudentBase):
    id: int
    user_id: Optional[int] = None

    class Config:
        model_config = {"from_attributes": True} # <--- Yangi uslub


class AssessmentBase(BaseModel):
    code: str
    version: str
    language: str = "uz"
    json_schema: Any
    scoring_rules: Any


class AssessmentCreate(AssessmentBase):
    pass


class AssessmentRead(AssessmentBase):
    id: int

    class Config:
        model_config = {"from_attributes": True} # <--- Yangi uslub


class AssessmentSessionCreate(BaseModel):
    student_id: int
    assessment_id: int


class AnswerIn(BaseModel):
    question_id: str
    answer_value: float


class SessionSubmit(BaseModel):
    answers: List[AnswerIn]


class ScoreRead(BaseModel):
    scale_code: str
    raw: float
    t_score: Optional[float]
    percentile: Optional[float]

    class Config:
        model_config = {"from_attributes": True} # <--- Yangi uslub


class CareerRecommendationRead(BaseModel):
    id: int
    created_at: datetime
    top_list: Any
    explanation: Optional[str]

    class Config:
        model_config = {"from_attributes": True} # <--- Yangi uslub


class AnalyticsRequest(BaseModel):
    group_a: List[float]
    group_b: List[float]


class CorrelationRequest(BaseModel):
    x: List[float]
    y: List[float]


class AIChatRequest(BaseModel):
    message: str
    lang: str = "uz"

