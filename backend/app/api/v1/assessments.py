from datetime import datetime
from typing import Dict

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.rbac import get_current_claims, require_roles
from app.core.roles import Roles
from app.db.session import get_db
from app.models.models import (
    Answer,
    Assessment,
    AssessmentSession,
    CareerRecommendation,
    Score,
    Student,
)
from app.schemas.schemas import (
    AssessmentCreate,
    AssessmentRead,
    AssessmentSessionCreate,
    CareerRecommendationRead,
    ScoreRead,
    SessionSubmit,
)
from app.services.recommendation_service import rule_based_reco
from app.services.scoring_service import score_assessment

router = APIRouter(prefix="/assessments", tags=["assessments"])


@router.post(
    "/", response_model=AssessmentRead, dependencies=[Depends(require_roles(Roles.ADMIN, Roles.ILMIY_RAHBAR))]
)
def create_assessment(payload: AssessmentCreate, db: Session = Depends(get_db)):
    assessment = Assessment(**payload.dict())
    db.add(assessment)
    db.commit()
    db.refresh(assessment)
    return assessment


@router.get("/", response_model=list[AssessmentRead])
def list_assessments(db: Session = Depends(get_db)):
    return db.query(Assessment).all()


@router.post("/sessions", response_model=int, dependencies=[Depends(require_roles(Roles.PSIXOLOG, Roles.OQUVCHI, Roles.ADMIN))])
def start_session(
    payload: AssessmentSessionCreate,
    db: Session = Depends(get_db),
    claims: dict = Depends(get_current_claims),
):
    student = db.query(Student).get(payload.student_id)
    assessment = db.query(Assessment).get(payload.assessment_id)
    if not student or not assessment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not found")

    # O'quvchi o'zi bo'lmagan student uchun sessiya boshlay olmasligi uchun tekshiruv
    role = claims.get("role")
    if role == Roles.OQUVCHI and student.user_id != int(claims["sub"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    session = AssessmentSession(
        student_id=student.id, assessment_id=assessment.id, status="in_progress"
    )
    db.add(session)
    db.commit()
    db.refresh(session)
    return session.id


@router.post(
    "/sessions/{session_id}/submit",
    response_model=list[ScoreRead],
    dependencies=[Depends(require_roles(Roles.PSIXOLOG, Roles.OQUVCHI, Roles.ADMIN))],
)
def submit_session(
    session_id: int,
    payload: SessionSubmit,
    db: Session = Depends(get_db),
    claims: dict = Depends(get_current_claims),
):
    session = db.query(AssessmentSession).get(session_id)
    if not session:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session not found")
    assessment = session.assessment

    # O'quvchi faqat o'z sessiyasini topshira oladi
    role = claims.get("role")
    if role == Roles.OQUVCHI and session.student.user_id != int(claims["sub"]):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    # save answers
    db.query(Answer).filter(Answer.session_id == session.id).delete()
    answer_map: Dict[str, float] = {}
    for a in payload.answers:
        ans = Answer(
            session_id=session.id,
            question_id=a.question_id,
            answer_value=a.answer_value,
        )
        db.add(ans)
        answer_map[a.question_id] = a.answer_value
    # scoring
    scores_dict = score_assessment(answer_map, assessment.scoring_rules)
    db.query(Score).filter(Score.session_id == session.id).delete()
    score_rows: list[Score] = []
    for scale_code, raw in scores_dict.items():
        score = Score(session_id=session.id, scale_code=scale_code, raw=raw)
        db.add(score)
        score_rows.append(score)

    # rule-based recommendation
    recos = rule_based_reco(scores_dict)
    if recos:
        top_list = [{"direction": r[0], "reason": r[1]} for r in recos]
        rec = CareerRecommendation(
            student_id=session.student_id,
            top_list=top_list,
            explanation="Qoidaviy model asosida tavsiya.",
        )
        db.add(rec)

    session.status = "finished"
    session.finished_at = datetime.utcnow()
    db.commit()
    return [ScoreRead.from_orm(s) for s in score_rows]


@router.get(
    "/students/{student_id}/recommendations",
    response_model=list[CareerRecommendationRead],
    dependencies=[Depends(require_roles(Roles.PSIXOLOG, Roles.OTA_ONA, Roles.OQUVCHI, Roles.ADMIN))],
)
def get_student_recommendations(
    student_id: int,
    db: Session = Depends(get_db),
    claims: dict = Depends(get_current_claims),
):
    # O'quvchi faqat o'z tavsiyasini ko'radi
    role = claims.get("role")
    if role == Roles.OQUVCHI:
        student = db.query(Student).get(student_id)
        if not student or student.user_id != int(claims["sub"]):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")

    recs = (
        db.query(CareerRecommendation)
        .filter(CareerRecommendation.student_id == student_id)
        .order_by(CareerRecommendation.created_at.desc())
        .all()
    )
    return recs

