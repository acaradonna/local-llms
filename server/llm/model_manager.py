"""
Model manager for loading and caching Hugging Face models.
Implements lazy loading and caching to avoid reloading models on each request.
"""

import logging
from typing import Dict, Tuple, Optional
from transformers import AutoModelForCausalLM, AutoTokenizer, PreTrainedModel, PreTrainedTokenizer
from .quantization import get_quantization_config, should_warn_about_cpu

logger = logging.getLogger(__name__)


class ModelManager:
    """
    Manages loading and caching of Hugging Face models and tokenizers.
    
    Models are loaded lazily on first use and cached in memory.
    Uses device_map="auto" for automatic device placement and 4-bit quantization when available.
    """
    
    def __init__(self):
        """Initialize the model manager with an empty cache."""
        self._cache: Dict[str, Tuple[PreTrainedModel, PreTrainedTokenizer]] = {}
        self._quantization_config = get_quantization_config()
        
        if self._quantization_config is None:
            logger.warning(
                "No GPU/bitsandbytes detected. Large models (7B+) may be slow or cause OOM on CPU. "
                "Consider using smaller models like microsoft/phi-2 or google/gemma-2b."
            )
    
    def get_model(self, model_name: str) -> Tuple[PreTrainedModel, PreTrainedTokenizer]:
        """
        Get a model and tokenizer, loading from cache if available.
        
        Args:
            model_name: Hugging Face model identifier (e.g., "microsoft/phi-2")
            
        Returns:
            Tuple of (model, tokenizer)
            
        Raises:
            Exception: If model loading fails
        """
        if model_name in self._cache:
            logger.info(f"Using cached model: {model_name}")
            return self._cache[model_name]
        
        logger.info(f"Loading model: {model_name}")
        
        # Warn about potential issues with large models on CPU
        if should_warn_about_cpu(model_name, self._quantization_config):
            logger.warning(
                f"Loading {model_name} without GPU/quantization. "
                "This may be slow or cause out-of-memory errors."
            )
        
        try:
            # Load tokenizer
            logger.info(f"Loading tokenizer for {model_name}...")
            tokenizer = AutoTokenizer.from_pretrained(
                model_name, 
                trust_remote_code=True
            )
            
            # Set pad token if not present
            if tokenizer.pad_token_id is None and tokenizer.eos_token_id is not None:
                tokenizer.pad_token = tokenizer.eos_token
            
            # Load model with quantization if available
            logger.info(f"Loading model weights for {model_name}...")
            model = AutoModelForCausalLM.from_pretrained(
                model_name,
                device_map="auto",
                quantization_config=self._quantization_config,
                trust_remote_code=True,
            )
            
            logger.info(f"Successfully loaded {model_name}")
            
            # Cache the model and tokenizer
            self._cache[model_name] = (model, tokenizer)
            
            return model, tokenizer
            
        except Exception as e:
            logger.error(f"Failed to load model {model_name}: {e}")
            raise
    
    def unload_model(self, model_name: str) -> bool:
        """
        Unload a model from cache to free memory.
        
        Args:
            model_name: Model identifier to unload
            
        Returns:
            True if model was unloaded, False if not in cache
        """
        if model_name in self._cache:
            logger.info(f"Unloading model: {model_name}")
            del self._cache[model_name]
            return True
        return False
    
    def clear_cache(self) -> None:
        """Clear all cached models to free memory."""
        logger.info("Clearing all cached models")
        self._cache.clear()
    
    def list_cached_models(self) -> list[str]:
        """
        Get list of currently cached model names.
        
        Returns:
            List of model identifiers currently in cache
        """
        return list(self._cache.keys())


# Global singleton instance
_model_manager: Optional[ModelManager] = None


def get_model_manager() -> ModelManager:
    """
    Get the global ModelManager singleton instance.
    
    Returns:
        The global ModelManager instance
    """
    global _model_manager
    if _model_manager is None:
        _model_manager = ModelManager()
    return _model_manager

