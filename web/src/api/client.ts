/**
 * API client for communicating with the LLM backend.
 */

import type { ChatRequest, ChatResponse, ModelsResponse } from '../types';

const API_BASE = '/api';

/**
 * Fetch available models from the backend.
 */
export async function fetchModels(recommendedOnly = false): Promise<ModelsResponse> {
  const url = `${API_BASE}/models${recommendedOnly ? '?recommended_only=true' : ''}`;
  const response = await fetch(url);
  
  if (!response.ok) {
    throw new Error(`Failed to fetch models: ${response.statusText}`);
  }
  
  return response.json();
}

/**
 * Send a chat completion request (non-streaming).
 */
export async function sendChatCompletion(request: ChatRequest): Promise<ChatResponse> {
  const response = await fetch(`${API_BASE}/chat/completions`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });
  
  if (!response.ok) {
    const error = await response.text();
    throw new Error(`Chat completion failed: ${error}`);
  }
  
  return response.json();
}

/**
 * Stream a chat completion using Server-Sent Events.
 * 
 * @param request - The chat request
 * @param onDelta - Callback for each token/chunk received
 * @param onDone - Callback when streaming is complete
 * @param onError - Callback for errors
 */
export async function streamChatCompletion(
  request: ChatRequest,
  onDelta: (text: string) => void,
  onDone?: () => void,
  onError?: (error: Error) => void
): Promise<void> {
  try {
    const response = await fetch(`${API_BASE}/chat/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });
    
    if (!response.ok) {
      throw new Error(`Stream failed: ${response.statusText}`);
    }
    
    const reader = response.body?.getReader();
    if (!reader) {
      throw new Error('Response body is not readable');
    }
    
    const decoder = new TextDecoder();
    let buffer = '';
    
    while (true) {
      const { value, done } = await reader.read();
      
      if (done) {
        break;
      }
      
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      
      // Keep the last incomplete line in the buffer
      buffer = lines.pop() || '';
      
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6));
            
            if (data.content) {
              onDelta(data.content);
            }
          } catch (e) {
            console.error('Failed to parse SSE data:', e);
          }
        } else if (line.startsWith('event: ')) {
          const event = line.slice(7);
          
          if (event === 'done') {
            onDone?.();
            return;
          } else if (event === 'error') {
            // Next line should have the error data
            continue;
          }
        }
      }
    }
    
    onDone?.();
  } catch (error) {
    onError?.(error instanceof Error ? error : new Error(String(error)));
  }
}

/**
 * Check if the backend is healthy.
 */
export async function checkHealth(): Promise<{ status: string }> {
  const response = await fetch(`${API_BASE}/health`);
  
  if (!response.ok) {
    throw new Error('Health check failed');
  }
  
  return response.json();
}

