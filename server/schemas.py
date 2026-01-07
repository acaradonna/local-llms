"""
Pydantic schemas for API requests and responses.
"""

from typing import List, Literal, Optional
from pydantic import BaseModel, Field


class Message(BaseModel):
    """A single chat message."""
    role: Literal["user", "assistant", "system"]
    content: str


class ChatRequest(BaseModel):
    """Request for chat completion."""
    model: str = Field(..., description="Model name from Hugging Face")
    messages: List[Message] = Field(..., description="Conversation history")
    max_tokens: int = Field(default=512, ge=1, le=4096, description="Maximum tokens to generate")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Sampling temperature")
    stream: bool = Field(default=False, description="Whether to stream the response")


class ChatResponse(BaseModel):
    """Response from chat completion."""
    model: str
    message: Message
    usage: Optional[dict] = None


class ChatChunk(BaseModel):
    """A chunk of streaming chat response."""
    content: str


class ModelInfo(BaseModel):
    """Information about an available model."""
    name: str
    size: str
    description: str
    recommended: bool
    pros: List[str]
    cons: List[str]
    use_cases: List[str]


class ModelsResponse(BaseModel):
    """Response containing list of available models."""
    models: List[ModelInfo]

