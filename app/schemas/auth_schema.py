from typing import Literal

from pydantic import BaseModel, Field


class AuthLoginRequest(BaseModel):
    email: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class AuthLoginResponse(BaseModel):
    success: bool
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: Literal["mahasiswa", "dosen"]


class AuthRefreshRequest(BaseModel):
    refresh_token: str = Field(..., min_length=1)


class AuthRegisterRequest(BaseModel):
    name: str = Field(..., min_length=1)
    role: Literal["mahasiswa", "dosen"]
    identity_number: str = Field(..., min_length=1)
    email: str = Field(..., min_length=1)
    password: str = Field(..., min_length=1)


class AuthRegisterResponse(BaseModel):
    success: bool
    message: str
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    role: Literal["mahasiswa", "dosen"]


class AuthLogoutRequest(BaseModel):
    refresh_token: str | None = None


class AuthLogoutResponse(BaseModel):
    success: bool
    message: str
