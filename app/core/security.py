import base64
import hashlib
import hmac
import json
import secrets
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.models import TokenBlacklist


def _b64url_encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).rstrip(b"=").decode("ascii")


def _b64url_decode(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(f"{value}{padding}".encode("ascii"))


def get_password_hash(password: str) -> str:
    salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100000)
    return f"pbkdf2_sha256$100000${salt}${dk.hex()}"


def verify_password(plain_password: str, stored_password: str) -> bool:
    if stored_password.startswith("pbkdf2_sha256$"):
        try:
            _, iterations, salt, password_hash = stored_password.split("$", 3)
            dk = hashlib.pbkdf2_hmac(
                "sha256",
                plain_password.encode("utf-8"),
                salt.encode("utf-8"),
                int(iterations),
            )
            return hmac.compare_digest(dk.hex(), password_hash)
        except (ValueError, TypeError):
            return False

    # Backward compatible with legacy plain-text password records.
    return hmac.compare_digest(plain_password, stored_password)


def _create_token(subject: str, role: str, user_id: int, token_type: str, expires_delta: timedelta) -> str:
    now = datetime.now(timezone.utc)
    expires_at = now + expires_delta
    jti = uuid4().hex
    payload = {
        "sub": subject,
        "role": role,
        "user_id": user_id,
        "iat": int(now.timestamp()),
        "exp": int(expires_at.timestamp()),
        "jti": jti,
        "token_type": token_type,
    }

    header = {"alg": "HS256", "typ": "JWT"}
    encoded_header = _b64url_encode(json.dumps(header, separators=(",", ":")).encode("utf-8"))
    encoded_payload = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
    signature = hmac.new(
        settings.jwt_secret_key.encode("utf-8"),
        signing_input,
        hashlib.sha256,
    ).digest()

    return f"{encoded_header}.{encoded_payload}.{_b64url_encode(signature)}"


def create_access_token(subject: str, role: str, user_id: int) -> str:
    return _create_token(
        subject=subject,
        role=role,
        user_id=user_id,
        token_type="access",
        expires_delta=timedelta(minutes=settings.JWT_EXPIRE_MINUTES),
    )


def create_refresh_token(subject: str, role: str, user_id: int) -> str:
    return _create_token(
        subject=subject,
        role=role,
        user_id=user_id,
        token_type="refresh",
        expires_delta=timedelta(days=settings.JWT_REFRESH_EXPIRE_DAYS),
    )


def decode_access_token(token: str) -> dict:
    payload = _decode_token(token)
    if payload.get("token_type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token tidak valid")
    return payload


def decode_refresh_token(token: str) -> dict:
    payload = _decode_token(token)
    if payload.get("token_type") != "refresh":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token tidak valid")
    return payload


def _decode_token(token: str) -> dict:
    try:
        encoded_header, encoded_payload, encoded_signature = token.split(".", 2)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token tidak valid") from exc

    try:
        signing_input = f"{encoded_header}.{encoded_payload}".encode("ascii")
        expected_signature = hmac.new(
            settings.jwt_secret_key.encode("utf-8"),
            signing_input,
            hashlib.sha256,
        ).digest()
        actual_signature = _b64url_decode(encoded_signature)

        if not hmac.compare_digest(expected_signature, actual_signature):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token tidak valid")

        payload = json.loads(_b64url_decode(encoded_payload).decode("utf-8"))
    except (UnicodeDecodeError, ValueError, json.JSONDecodeError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token tidak valid")

    exp = payload.get("exp")
    if not isinstance(exp, int):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token tidak valid")

    if int(datetime.now(timezone.utc).timestamp()) >= exp:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token kedaluwarsa")

    jti = payload.get("jti")
    if not isinstance(jti, str) or not jti:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Token tidak valid")

    return payload


def is_token_revoked(db: Session, jti: str) -> bool:
    return (
        db.query(TokenBlacklist.id)
        .filter(TokenBlacklist.jti == jti)
        .first()
        is not None
    )


def revoke_token(db: Session, token: str, reason: str | None = None) -> None:
    payload = _decode_token(token)
    jti = payload["jti"]
    token_type = payload["token_type"]
    subject = payload["sub"]
    expires_at = datetime.fromtimestamp(payload["exp"], tz=timezone.utc)

    existing = db.query(TokenBlacklist).filter(TokenBlacklist.jti == jti).first()
    if existing is not None:
        return

    db.add(
        TokenBlacklist(
            jti=jti,
            token_type=token_type,
            subject=subject,
            expires_at=expires_at,
            reason=reason,
        )
    )
    db.commit()


def revoke_token_pair(db: Session, access_token: str | None, refresh_token: str | None, reason: str | None = None) -> None:
    if access_token:
        revoke_token(db, access_token, reason=reason)
    if refresh_token:
        revoke_token(db, refresh_token, reason=reason)