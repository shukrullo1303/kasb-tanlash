from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.rbac import get_current_claims, require_roles
from app.core.roles import Roles
from app.db.session import get_db
from app.models.models import Student
from app.schemas.schemas import StudentCreate, StudentRead

router = APIRouter(prefix="/students", tags=["students"])


@router.post("/", response_model=StudentRead, dependencies=[Depends(require_roles(Roles.ADMIN, Roles.PSIXOLOG, Roles.ILMIY_RAHBAR))])
def create_student(payload: StudentCreate, db: Session = Depends(get_db)):
    student = Student(**payload.dict())
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@router.get("/{student_id}", response_model=StudentRead, dependencies=[Depends(require_roles(Roles.ADMIN, Roles.PSIXOLOG, Roles.ILMIY_RAHBAR, Roles.SINF_RAHBAR))])
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).get(student_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return student


@router.get("/", response_model=list[StudentRead], dependencies=[Depends(require_roles(Roles.ADMIN, Roles.PSIXOLOG, Roles.ILMIY_RAHBAR, Roles.SINF_RAHBAR))])
def list_students(db: Session = Depends(get_db)):
    return db.query(Student).all()


@router.get("/me", response_model=StudentRead, dependencies=[Depends(require_roles(Roles.OQUVCHI))])
def get_my_student_profile(
    db: Session = Depends(get_db), claims: dict = Depends(get_current_claims)
):
    """
    O'quvchi uchun o'ziga biriktirilgan student profilini qaytaradi.
    """
    user_id = int(claims["sub"])
    student = db.query(Student).filter(Student.user_id == user_id).first()
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student profile not found")
    return student

