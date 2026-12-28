"""
AI Assistant API
================

Provides a chat endpoint for the Campus Energy Intelligence assistant.

Endpoint:
    POST /api/assistant/chat

The endpoint receives a natural-language question, passes it to the
local Ollama-powered assistant service, and returns the generated answer.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.services.ai_assistant import chat_with_assistant

router = APIRouter(prefix="/api/assistant", tags=["AI Assistant"])


class ChatRequest(BaseModel):
    """Validate incoming chat requests."""

    message: str = Field(
        min_length=1,
        max_length=2000,
        description="User's energy-related question.",
    )


class ChatResponse(BaseModel):
    """Structure the assistant's response."""

    answer: str


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """Generate an AI response to a user's energy question."""

    try:
        answer = chat_with_assistant(request.message)

        return ChatResponse(answer=answer)

    except Exception as error:
        raise HTTPException(
            status_code=503,
            detail=(
                "The AI assistant is currently unavailable. "
                "Please make sure Ollama is running."
            ),
        ) from error