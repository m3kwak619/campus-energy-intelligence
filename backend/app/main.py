
"""
Campus Energy Intelligence API
==============================

This module initializes the FastAPI application and registers
the API routers used by the Campus Energy Intelligence project.

Project Description:
    Campus Energy Intelligence is an energy management simulation
    for a hypothetical university campus.

    The application provides REST API endpoints for:
        - Annual campus energy summaries.
        - Solar generation scenario comparisons.
        - Solar installation calculations.
        - Battery storage and energy cost simulations.

    All campus energy datasets are independently generated synthetic
    data. No actual University of Waterloo operational data is used.

Application Configuration:
    Title:
        Campus Energy Intelligence API

    Version:
        0.1.0

API Routers:
    - Energy Router:
        Provides annual energy summaries and scenario comparisons.

    - Solar Router:
        Provides solar installation assumptions and calculations.

General Endpoints:
    GET /
        Confirms that the API application is running.

    GET /health
        Returns a basic health status response.

Dependencies:
    - FastAPI: Creates the web application and handles HTTP requests.
    - Energy API router: Registers energy-related endpoints.
    - Solar API router: Registers solar-related endpoints.

External References:
    FastAPI Documentation:
    https://fastapi.tiangolo.com/

    Reference for application initialization, route registration,
    and path operation definitions.

Limitations:
    The health endpoint provides a basic application-level status.
    It does not independently verify database availability,
    dataset integrity, or the health of external services.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.app.api.solar import router as solar_router

from backend.app.api.energy import router as energy_router

app = FastAPI(
    title="Campus Energy Intelligence API",
    description="Energy management simulation for a hypothetical university campus",
    version="0.1.0",
)

# Allow the local React frontend to communicate with the FastAPI backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routes
app.include_router(energy_router)
app.include_router(solar_router)


@app.get("/")
def home():
    return {
        "message": "Campus Energy Intelligence API is running!"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }