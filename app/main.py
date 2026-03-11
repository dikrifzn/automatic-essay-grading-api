from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.config import settings
from app.routers import grade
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


@app.get("/")
def root():
    return {
        "message": "Automatic Essay Grading API Running",
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "base_path": settings.API_PREFIX,
    }