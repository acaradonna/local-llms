/**
 * Type definitions for the LLM chat application.
 */

export interface Message {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

export interface ChatRequest {
  model: string;
  messages: Message[];
  max_tokens?: number;
  temperature?: number;
  stream?: boolean;
}

export interface ChatResponse {
  model: string;
  message: Message;
  usage?: Record<string, unknown>;
}

export interface ModelInfo {
  name: string;
  size: string;
  description: string;
  recommended: boolean;
  pros: string[];
  cons: string[];
  use_cases: string[];
}

export interface ModelsResponse {
  models: ModelInfo[];
}

export interface ChatState {
  messages: Message[];
  selectedModel: string;
  maxTokens: number;
  temperature: number;
  isGenerating: boolean;
}

