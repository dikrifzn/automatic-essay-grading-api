from fastapi import FastAPI
from app.db.database import Base, engine
from app.routers import user

Base.metadata.create_all(bind=engine)

app = FastAPI(title="FastAPI Best Practice")

app.include_router(user.router, prefix="/users", tags=["Users"])