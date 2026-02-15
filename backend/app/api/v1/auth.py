from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import Form
from sqlalchemy.orm import Session

from app.core.security import create_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models.models import User
from app.schemas.schemas import Token, UserCreate, UserRead
from app.core.rbac import get_current_claims

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead)
def register_user(payload: UserCreate, db: Session = Depends(get_db)):
    existing = (
        db.query(User)
        .filter(
            (User.phone == payload.phone) | (User.email == payload.email)
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="User already exists"
        )
    user = User(
        role=payload.role,
        phone=payload.phone,
        email=payload.email,
        password_hash=hash_password(payload.password),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
):
    user = (
        db.query(User)
        .filter(
            (User.phone == form_data.username) | (User.email == form_data.username)
        )
        .first()
    )
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect credentials"
        )
    token = create_access_token(sub=str(user.id), role=user.role)
    return Token(access_token=token)


@router.post("/register_form", response_model=UserRead)
def register_form(
    username: str = Form(...),
    password: str = Form(...),
    role: str = Form("Oquvchi"),
    db: Session = Depends(get_db),
):
    # accept either phone or email as username
    phone = None
    email = None
    if "@" in username:
        email = username
    else:
        phone = username

    existing = (
        db.query(User)
        .filter(
            (User.phone == phone) | (User.email == email)
        )
        .first()
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="User already exists"
        )
    user = User(
        role=role,
        phone=phone,
        email=email,
        password_hash=hash_password(password),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.get("/me", response_model=UserRead)
def read_me(
    db: Session = Depends(get_db), claims: dict = Depends(get_current_claims)
):
    user_id = int(claims["sub"])
    user = db.query(User).get(user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

