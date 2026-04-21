from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    get_password_hash,
    is_token_revoked,
    revoke_token,
    revoke_token_pair,
    verify_password,
)
from app.database.database import get_db
from app.database.models import User
from app.schemas.auth_schema import (
    AuthLoginRequest,
    AuthLoginResponse,
    AuthLogoutRequest,
    AuthLogoutResponse,
    AuthRefreshRequest,
    AuthRegisterRequest,
    AuthRegisterResponse,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=AuthLoginResponse)
def login(payload: AuthLoginRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    is_email_valid = user is not None
    is_password_valid = user is not None and verify_password(payload.password, user.password)

    if not (is_email_valid and is_password_valid):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email atau password tidak valid",
        )

    access_token = create_access_token(subject=user.email, role=user.role, user_id=user.id)
    refresh_token = create_refresh_token(subject=user.email, role=user.role, user_id=user.id)
    return AuthLoginResponse(
        success=True,
        access_token=access_token,
        refresh_token=refresh_token,
        role=user.role,
    )


@router.post("/register", response_model=AuthRegisterResponse, status_code=status.HTTP_201_CREATED)
def register(payload: AuthRegisterRequest, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    identity_number = payload.identity_number.strip()

    existing_email = db.query(User).filter(User.email == email).first()
    if existing_email is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email sudah terdaftar")

    existing_identity = db.query(User).filter(User.identity_number == identity_number).first()
    if existing_identity is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Nomor induk sudah terdaftar",
        )

    user = User(
        name=payload.name.strip(),
        role=payload.role,
        identity_number=identity_number,
        email=email,
        password=get_password_hash(payload.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    access_token = create_access_token(subject=user.email, role=user.role, user_id=user.id)
    refresh_token = create_refresh_token(subject=user.email, role=user.role, user_id=user.id)
    return AuthRegisterResponse(
        success=True,
        message="Registrasi berhasil",
        access_token=access_token,
        refresh_token=refresh_token,
        role=user.role,
    )


@router.post("/refresh", response_model=AuthLoginResponse)
def refresh_token(payload: AuthRefreshRequest, db: Session = Depends(get_db)):
    refresh_payload = decode_refresh_token(payload.refresh_token)

    if is_token_revoked(db, refresh_payload["jti"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token sudah tidak valid")

    user = db.query(User).filter(User.email == refresh_payload["sub"]).first()
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User tidak ditemukan")

    revoke_token(db, payload.refresh_token, reason="refresh-rotation")

    access_token = create_access_token(subject=user.email, role=user.role, user_id=user.id)
    new_refresh_token = create_refresh_token(subject=user.email, role=user.role, user_id=user.id)
    return AuthLoginResponse(
        success=True,
        access_token=access_token,
        refresh_token=new_refresh_token,
        role=user.role,
    )


@router.post("/logout", response_model=AuthLogoutResponse)
def logout(
    payload: AuthLogoutRequest | None = None,
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Header Authorization Bearer token wajib diisi",
        )

    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token tidak valid",
        )

    refresh_token_value = payload.refresh_token if payload else None
    revoke_token_pair(db, access_token=token, refresh_token=refresh_token_value, reason="logout")
    return AuthLogoutResponse(success=True, message="Logout berhasil")
