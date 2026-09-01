"""Autentifikatsiya endpointlari."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.api.deps import AdminUser, CurrentUser, DbSession
from app.core.config import settings
from app.core.security import create_access_token, hash_password, verify_password
from app.models import User
from app.schemas.auth import LoginRequest, Token, UserCreate, UserRead, UserUpdate

router = APIRouter(prefix="/auth", tags=["auth"])


def _authenticate(db: DbSession, username: str, password: str) -> User:
    user = db.scalar(select(User).where(User.username == username))
    # Foydalanuvchi topilmasa ham parolni tekshirmaymiz, lekin xabar bir xil:
    # mavjud loginlarni aniqlab olishning oldini oladi.
    if user is None or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Login yoki parol noto'g'ri.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Hisob faolsizlantirilgan."
        )
    return user


def _issue_token(user: User) -> Token:
    token = create_access_token(str(user.id), extra={"role": user.role.value})
    return Token(
        access_token=token,
        expires_in=settings.access_token_expire_minutes * 60,
        user=UserRead.model_validate(user),
    )


@router.post("/login", response_model=Token, summary="Tizimga kirish (OAuth2 form)")
def login(
    db: DbSession,
    form: Annotated[OAuth2PasswordRequestForm, Depends()],
) -> Token:
    return _issue_token(_authenticate(db, form.username, form.password))


@router.post("/login-json", response_model=Token, summary="Tizimga kirish (JSON)")
def login_json(db: DbSession, payload: LoginRequest) -> Token:
    return _issue_token(_authenticate(db, payload.username, payload.password))


@router.get("/me", response_model=UserRead, summary="Joriy foydalanuvchi")
def read_me(user: CurrentUser) -> User:
    return user


@router.get("/users", response_model=list[UserRead], summary="Foydalanuvchilar ro'yxati")
def list_users(db: DbSession, _: AdminUser) -> list[User]:
    return list(db.scalars(select(User).order_by(User.id)))


@router.post(
    "/users",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Yangi foydalanuvchi",
)
def create_user(db: DbSession, _: AdminUser, payload: UserCreate) -> User:
    if db.scalar(select(User).where(User.username == payload.username)):
        raise HTTPException(status_code=409, detail="Bunday login allaqachon mavjud.")
    user = User(
        username=payload.username,
        email=payload.email,
        full_name=payload.full_name,
        role=payload.role,
        is_active=payload.is_active,
        hashed_password=hash_password(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.patch("/users/{user_id}", response_model=UserRead, summary="Foydalanuvchini tahrirlash")
def update_user(db: DbSession, admin: AdminUser, user_id: int, payload: UserUpdate) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi.")
    data = payload.model_dump(exclude_unset=True)
    password = data.pop("password", None)
    if password:
        user.hashed_password = hash_password(password)
    if user.id == admin.id and data.get("is_active") is False:
        raise HTTPException(status_code=400, detail="O'z hisobingizni o'chira olmaysiz.")
    for field, value in data.items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user


@router.delete(
    "/users/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Foydalanuvchini o'chirish",
)
def delete_user(db: DbSession, admin: AdminUser, user_id: int) -> None:
    if user_id == admin.id:
        raise HTTPException(status_code=400, detail="O'z hisobingizni o'chira olmaysiz.")
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Foydalanuvchi topilmadi.")
    db.delete(user)
    db.commit()
