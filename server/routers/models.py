"""
Models endpoint - provides list of available models.
Based on scripts/list_models.py data.
"""

from fastapi import APIRouter
from typing import List
from ..schemas import ModelInfo, ModelsResponse

router = APIRouter(prefix="/api/models", tags=["models"])

# Model catalog based on scripts/list_models.py
AVAILABLE_MODELS = [
    {
        "name": "mistralai/Mistral-7B-Instruct-v0.2",
        "size": "7B parameters (~14GB download, ~4GB with quantization)",
        "description": "Excellent general-purpose model, great for chat and instruction following",
        "recommended": True,
        "pros": ["High quality responses", "Good instruction following", "Active development"],
        "cons": ["Larger download", "Slower on CPU"],
        "use_cases": ["Chat", "Q&A", "Content generation", "Code assistance"]
    },
    {
        "name": "microsoft/phi-2",
        "size": "2.7B parameters (~5GB download, ~2GB with quantization)",
        "description": "Small but capable model, great for testing and learning",
        "recommended": True,
        "pros": ["Fast", "Small size", "Good for learning", "Runs well on CPU"],
        "cons": ["Less capable than larger models"],
        "use_cases": ["Testing", "Learning", "Simple tasks", "Low-resource environments"]
    },
    {
        "name": "google/gemma-2b",
        "size": "2B parameters (~4GB download, ~1.5GB with quantization)",
        "description": "Google's efficient small model",
        "recommended": True,
        "pros": ["Very fast", "Efficient", "Good quality for size"],
        "cons": ["Smaller context window"],
        "use_cases": ["Quick tasks", "Embedded systems", "Testing"]
    },
    {
        "name": "meta-llama/Llama-2-7b-chat-hf",
        "size": "7B parameters (~14GB download, ~4GB with quantization)",
        "description": "Meta's popular Llama 2 model, requires HF account approval",
        "recommended": False,
        "pros": ["High quality", "Well-tested", "Good documentation"],
        "cons": ["Requires license acceptance", "Gated access"],
        "use_cases": ["Chat", "General purpose", "Research"]
    },
    {
        "name": "mistralai/Mistral-7B-v0.1",
        "size": "7B parameters (~14GB download, ~4GB with quantization)",
        "description": "Base Mistral model (not instruction-tuned)",
        "recommended": False,
        "pros": ["Good for fine-tuning", "Flexible"],
        "cons": ["Not instruction-tuned", "Needs prompting expertise"],
        "use_cases": ["Fine-tuning", "Custom applications", "Research"]
    },
    {
        "name": "tiiuae/falcon-7b-instruct",
        "size": "7B parameters (~14GB download, ~4GB with quantization)",
        "description": "Open-source model from Technology Innovation Institute",
        "recommended": False,
        "pros": ["Fully open", "Commercial use allowed"],
        "cons": ["Less popular than Mistral/Llama"],
        "use_cases": ["Commercial projects", "Research"]
    },
]


@router.get("", response_model=ModelsResponse)
async def list_models(recommended_only: bool = False) -> ModelsResponse:
    """
    Get list of available models.
    
    Args:
        recommended_only: If True, only return recommended models for beginners
        
    Returns:
        ModelsResponse containing list of available models
    """
    models = AVAILABLE_MODELS
    
    if recommended_only:
        models = [m for m in models if m["recommended"]]
    
    return ModelsResponse(
        models=[ModelInfo(**model) for model in models]
    )

