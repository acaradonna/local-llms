"""
Prompt formatting utilities for different model types.
Extracted from scripts/chat.py for reuse in the web server.
"""

from typing import List, Dict


def model_is_instruct(model_name: str) -> bool:
    """
    Heuristic: treat models with 'instruct' or 'chat' as instruction models.
    
    Args:
        model_name: The Hugging Face model identifier
        
    Returns:
        True if the model expects instruction format, False otherwise
    """
    name = model_name.lower()
    return ("instruct" in name) or ("chat" in name)


def build_prompt(
    conversation_history: List[Dict[str, str]], 
    user_message: str, 
    instruction_style: bool
) -> str:
    """
    Format the conversation depending on whether the model expects instruction format.
    
    Args:
        conversation_history: List of previous messages with 'role' and 'content' keys
        user_message: The new user message to append
        instruction_style: Whether to use instruction format ([INST] tags)
        
    Returns:
        Formatted prompt string ready for tokenization
    """
    if instruction_style:
        # Mistral/Llama instruction format with [INST] tags
        prompt = ""
        for msg in conversation_history:
            if msg["role"] == "user":
                prompt += f"[INST] {msg['content']} [/INST]"
            else:
                prompt += f" {msg['content']}\n"
        prompt += f"[INST] {user_message} [/INST]"
        return prompt
    else:
        # Simple chat format for base models: prefix roles
        transcript = ""
        for msg in conversation_history:
            role = "User" if msg["role"] == "user" else "Assistant"
            transcript += f"{role}: {msg['content']}\n"
        transcript += f"User: {user_message}\nAssistant:"
        return transcript

