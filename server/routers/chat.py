"""
Chat endpoints for LLM inference.
Provides both blocking and streaming chat completions.
"""

import logging
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse
from threading import Thread
from transformers import TextIteratorStreamer
import json

from ..schemas import ChatRequest, ChatResponse, Message
from ..llm.model_manager import get_model_manager
from ..llm.prompting import model_is_instruct, build_prompt

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("/completions", response_model=ChatResponse)
async def chat_completion(request: ChatRequest) -> ChatResponse:
    """
    Generate a chat completion (non-streaming).
    
    Args:
        request: ChatRequest with model, messages, and generation parameters
        
    Returns:
        ChatResponse with the assistant's message
        
    Raises:
        HTTPException: If model loading or generation fails
    """
    try:
        # Get model and tokenizer
        model_manager = get_model_manager()
        model, tokenizer = model_manager.get_model(request.model)
        
        # Determine if model uses instruction format
        instruction_style = model_is_instruct(request.model)
        
        # Extract conversation history (all messages except system messages for now)
        history = [
            {"role": msg.role, "content": msg.content}
            for msg in request.messages[:-1]
            if msg.role != "system"
        ]
        
        # Get the latest user message
        user_message = request.messages[-1].content
        
        # Build the prompt
        prompt = build_prompt(history, user_message, instruction_style)
        
        logger.info(f"Generating completion for model {request.model}")
        
        # Tokenize input
        inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
        
        # Generate response
        outputs = model.generate(
            **inputs,
            max_new_tokens=request.max_tokens,
            temperature=request.temperature,
            top_p=0.9,
            do_sample=request.temperature > 0,
            pad_token_id=tokenizer.eos_token_id,
        )
        
        # Decode response
        full_response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract just the new response for instruction models
        if instruction_style and "[/INST]" in full_response:
            response_text = full_response.split("[/INST]")[-1].strip()
        else:
            # For base models, take everything after the last "Assistant:" if present
            marker = "Assistant:"
            response_text = (
                full_response.split(marker)[-1].strip() 
                if marker in full_response 
                else full_response
            )
        
        logger.info(f"Generated {len(response_text)} characters")
        
        return ChatResponse(
            model=request.model,
            message=Message(role="assistant", content=response_text),
        )
        
    except Exception as e:
        logger.error(f"Error generating completion: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def chat_stream(request: ChatRequest):
    """
    Generate a streaming chat completion using Server-Sent Events (SSE).
    
    Args:
        request: ChatRequest with model, messages, and generation parameters
        
    Returns:
        EventSourceResponse that streams tokens as they are generated
        
    Raises:
        HTTPException: If model loading or generation fails
    """
    try:
        # Get model and tokenizer
        model_manager = get_model_manager()
        model, tokenizer = model_manager.get_model(request.model)
        
        # Determine if model uses instruction format
        instruction_style = model_is_instruct(request.model)
        
        # Extract conversation history
        history = [
            {"role": msg.role, "content": msg.content}
            for msg in request.messages[:-1]
            if msg.role != "system"
        ]
        
        # Get the latest user message
        user_message = request.messages[-1].content
        
        # Build the prompt
        prompt = build_prompt(history, user_message, instruction_style)
        
        logger.info(f"Starting streaming generation for model {request.model}")
        
        # Create the streaming generator
        async def generate_stream():
            try:
                # Tokenize input
                inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
                
                # Create streamer
                streamer = TextIteratorStreamer(
                    tokenizer,
                    skip_prompt=True,
                    skip_special_tokens=True,
                )
                
                # Generation kwargs
                gen_kwargs = dict(
                    **inputs,
                    max_new_tokens=request.max_tokens,
                    temperature=request.temperature,
                    top_p=0.9,
                    do_sample=request.temperature > 0,
                    pad_token_id=tokenizer.eos_token_id,
                    streamer=streamer,
                )
                
                # Start generation in a separate thread
                thread = Thread(target=model.generate, kwargs=gen_kwargs, daemon=True)
                thread.start()
                
                # Stream tokens as they are generated
                for text in streamer:
                    yield {
                        "event": "delta",
                        "data": json.dumps({"content": text})
                    }
                
                # Send done event
                yield {
                    "event": "done",
                    "data": json.dumps({"content": ""})
                }
                
            except Exception as e:
                logger.error(f"Error during streaming generation: {e}")
                yield {
                    "event": "error",
                    "data": json.dumps({"error": str(e)})
                }
        
        return EventSourceResponse(generate_stream())
        
    except Exception as e:
        logger.error(f"Error setting up streaming: {e}")
        raise HTTPException(status_code=500, detail=str(e))

