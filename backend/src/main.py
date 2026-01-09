"""
AI Textbook Tutor - FastAPI Application Entry Point

This is the main entry point for the AI Textbook Tutor backend.
All chatbot endpoints require authentication per Constitution V.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api import auth, chat

# Application instance
app = FastAPI(
    title="AI Textbook Tutor API",
    description="API for the AI Textbook Tutor System. All chatbot endpoints require authentication.",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "ai-textbook-tutor"}


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "service": "AI Textbook Tutor API",
        "version": "1.0.0",
        "docs": "/api/docs",
        "health": "/health",
    }


# API routers - Phase 2 Foundational
app.include_router(auth.router, prefix="/api/v1", tags=["Auth"])

# Phase 3: User Story 1 - Highlighted Text Q&A (MVP)
app.include_router(chat.router, prefix="/api/v1", tags=["Chat"])

# Additional routers to be added in future User Story phases:
# from src.api import chapters, terms, preferences
# app.include_router(chapters.router, prefix="/api/v1", tags=["Book"])
# app.include_router(terms.router, prefix="/api/v1", tags=["Book"])
# app.include_router(preferences.router, prefix="/api/v1", tags=["User"])
