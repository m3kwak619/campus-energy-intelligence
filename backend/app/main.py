"""
Campus Energy Intelligence API
==============================

Initializes the FastAPI application and registers the project API routers.

The application provides:
    - Annual campus energy summaries.
    - Solar generation scenario comparisons.
    - Solar installation calculations.
    - AI-powered energy analysis through a local Ollama model.

All campus energy datasets are independently generated synthetic data.
No actual University of Waterloo operational data is used.

General Endpoints:
    GET /
        Confirms that the API application is running.

    GET /health
        Returns a basic application health status.

API Routers:
    - Energy: Energy summaries and scenario comparisons.
    - Solar: Solar installation assumptions and calculations.
    - Assistant: Natural-language energy analysis using Ollama.

External References:
    FastAPI Documentation:
    https://fastapi.tiangolo.com/
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.energy import router as energy_router
from backend.app.api.solar import router as solar_router
from backend.app.api.assistant import router as assistant_router


app = FastAPI(
    title="Campus Energy Intelligence API",
    description=(
        "Energy management simulation and AI assistant "
        "for a hypothetical university campus"
    ),
    version="0.1.0",
)

# Allow the local React frontend to communicate with the FastAPI backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "https://campus-energy-intelligence-kappa.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes.
app.include_router(energy_router)
app.include_router(solar_router)
app.include_router(assistant_router)


@app.get("/")
def home():
    """Confirm that the API application is running."""

    return {
        "message": "Campus Energy Intelligence API is running!"
    }


@app.get("/health")
def health_check():
    """Return the basic application health status."""

    return {
        "status": "healthy"
    }