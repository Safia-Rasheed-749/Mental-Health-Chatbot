# -*- coding: utf-8 -*-
"""
=========================================================
Main FastAPI Application
Project : AI Mental Health Chatbot (FYP)
=========================================================
"""

from contextlib import asynccontextmanager
import asyncio
import importlib
import logging
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.chat_routes import router as chat_router
from app.api.auth_routes import router as auth_router
from app.api.mood_routes import router as mood_router
from app.api.journal_routes import router as journal_router
from app.api.application_routes import router as application_router
from app.database.connection import init_pool, close_pool

@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_pool()
    if os.getenv("CHAT_PRELOAD_MODELS", "").lower() in {"1", "true", "yes"}:
        print("Preloading chat models; first startup may take a few minutes.", flush=True)
        try:
            await asyncio.to_thread(
                importlib.import_module,
                "app.services.rag_chat_service",
            )
        except Exception:
            logging.getLogger(__name__).exception(
                "Chat model preload failed; chat will retry initialization on request."
            )
        else:
            print("Chat models are ready.", flush=True)
    yield
    close_pool()


app = FastAPI(

    title="AI Mental Health Chatbot API",

    description="Backend API for Emotion, Stress and Depression Detection",

    version="2.0.0",
    lifespan=lifespan,

)

# -------------------------------------------------------
# Root Endpoint
# -------------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "AI Mental Health Chatbot Backend Running Successfully!"
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/v1/models")
def list_models():
    """Dummy endpoint to satisfy automated client health/model probes."""
    return {
        "object": "list",
        "data": [
            {
                "id": "mindcare-ai-rag",
                "object": "model",
                "created": 1700000000,
                "owned_by": "mindcare"
            }
        ]
    }

# -------------------------------------------------------
# Register API Routes
# -------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://127.0.0.1:8501"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(chat_router)
app.include_router(auth_router)
app.include_router(mood_router)
app.include_router(journal_router)
app.include_router(application_router)
