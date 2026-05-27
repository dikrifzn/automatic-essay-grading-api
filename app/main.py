from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette.requests import Request
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.core.security import decode_access_token, is_token_revoked
from app.database.database import Base, SessionLocal, engine
from app.database import models  # noqa: F401
from app.routers import auth, grade, exam, question, exam_attempt, user_answer, user
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title=settings.APP_NAME,
    description="API untuk penilaian esai otomatis terintegrasi plugin Moodle",
    version=settings.APP_VERSION,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


PUBLIC_PATHS = {
    "/",
    "/docs",
    "/redoc",
    "/openapi.json",
    f"{settings.API_PREFIX}/health",
    f"{settings.API_PREFIX}/auth/login",
    f"{settings.API_PREFIX}/auth/register",
    f"{settings.API_PREFIX}/auth/refresh",
    f"{settings.API_PREFIX}/grade/moodle",
    f"{settings.API_PREFIX}/grade/moodle/batch",
}


@app.middleware("http")
async def jwt_auth_middleware(request: Request, call_next):
    path = request.url.path.rstrip("/") or "/"

    if request.method == "OPTIONS":
        return await call_next(request)

    if path in PUBLIC_PATHS:
        return await call_next(request)

    authorization = request.headers.get("Authorization", "")
    if not authorization.startswith("Bearer "):
        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "error": "Authorization Bearer token wajib diisi",
            },
        )

    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        return JSONResponse(
            status_code=401,
            content={
                "success": False,
                "error": "Token tidak valid",
            },
        )

    try:
        payload = decode_access_token(token)
    except StarletteHTTPException as exc:
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": str(exc.detail),
            },
        )

    db = SessionLocal()
    try:
        if is_token_revoked(db, payload["jti"]):
            return JSONResponse(
                status_code=401,
                content={
                    "success": False,
                    "error": "Token sudah logout",
                },
            )
    finally:
        db.close()

    return await call_next(request)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(_, exc: StarletteHTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": str(exc.detail),
        },
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_, exc: RequestValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": f"validation failed: {exc.errors()}",
        },
    )


@app.exception_handler(ValidationError)
async def pydantic_validation_exception_handler(_, exc: ValidationError):
    return JSONResponse(
        status_code=422,
        content={
            "success": False,
            "error": f"validation failed: {exc.errors()}",
        },
    )


app.include_router(grade.router, prefix=settings.API_PREFIX)
app.include_router(grade.utility_router, prefix=settings.API_PREFIX)
app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(user.router, prefix=settings.API_PREFIX)
app.include_router(exam.router, prefix=settings.API_PREFIX)
app.include_router(question.router, prefix=settings.API_PREFIX)
app.include_router(exam_attempt.router, prefix=settings.API_PREFIX)
app.include_router(user_answer.router, prefix=settings.API_PREFIX)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {
        "message": "Automatic Essay Grading API Running",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "base_path": settings.API_PREFIX,
    }