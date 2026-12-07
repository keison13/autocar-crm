import os
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from database.config import init_db
from routers.auth_router import router as auth_router
from routers.chat_router import router as chat_router
from routers.demanda_router import router as demanda_router
from routers.lead_router import router as lead_router
from routers.veiculo_router import router as veiculo_router

UPLOAD_DIR = Path(__file__).resolve().parent / "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(title="Voice CRM Automotivo", lifespan=lifespan)
app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(veiculo_router)
app.include_router(chat_router)
app.include_router(auth_router)
app.include_router(lead_router)
app.include_router(demanda_router)
