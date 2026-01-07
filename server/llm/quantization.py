"""
Quantization configuration utilities.
Extracted from scripts/chat.py and scripts/generate.py for reuse.
"""

import importlib
import torch
from transformers import BitsAndBytesConfig
from typing import Optional


def get_quantization_config() -> Optional[BitsAndBytesConfig]:
    """
    Return a 4-bit quantization config if bitsandbytes + CUDA are available; else None.
    
    4-bit quantization significantly reduces memory usage (~4x) with minimal quality loss.
    This is essential for running 7B+ parameter models on consumer hardware.
    
    Returns:
        BitsAndBytesConfig if quantization is available, None otherwise
    """
    if not torch.cuda.is_available():
        return None
    
    try:
        importlib.import_module("bitsandbytes")
    except Exception:
        return None
    
    return BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True,
        bnb_4bit_quant_type="nf4",
    )


def should_warn_about_cpu(model_name: str, quantization_config: Optional[BitsAndBytesConfig]) -> bool:
    """
    Determine if we should warn the user about CPU inference for large models.
    
    Args:
        model_name: The model identifier
        quantization_config: The quantization config (None if unavailable)
        
    Returns:
        True if we should warn about potential OOM or slow performance
    """
    if quantization_config is not None:
        return False  # GPU with quantization, should be fine
    
    # Check if it's a large model
    name_lower = model_name.lower()
    return "7b" in name_lower or "mistral" in name_lower or "llama" in name_lower

