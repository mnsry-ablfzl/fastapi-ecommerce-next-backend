from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import text

from app.core.config import settings
from app.db.session import engine
from app.api.api import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Attempting to connect to DB...")

    async with engine.begin() as conn:
        await conn.execute(text("SELECT 1"))

    print("Successfully connected to DB!")
    print(f"Successfully connected: {settings.DATABASE_URL}")
    yield

app = FastAPI(title="Mansoori's Ecommerce", version="0.1.0", lifespan=lifespan)

\
app.include_router(api_router)

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)