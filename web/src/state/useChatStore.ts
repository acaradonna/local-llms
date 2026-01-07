/**
 * Chat state management with localStorage persistence.
 */

import { useState, useEffect } from 'react';
import type { Message, ChatState } from '../types';

const STORAGE_KEY = 'llm-chat-state';
const DEFAULT_MODEL = 'microsoft/phi-2';
const DEFAULT_MAX_TOKENS = 512;
const DEFAULT_TEMPERATURE = 0.7;

function loadState(): Partial<ChatState> {
  try {
    const stored = localStorage.getItem(STORAGE_KEY);
    if (stored) {
      return JSON.parse(stored);
    }
  } catch (e) {
    console.error('Failed to load chat state:', e);
  }
  return {};
}

function saveState(state: Partial<ChatState>): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch (e) {
    console.error('Failed to save chat state:', e);
  }
}

export function useChatStore() {
  const [messages, setMessages] = useState<Message[]>(() => {
    const loaded = loadState();
    return loaded.messages || [];
  });
  
  const [selectedModel, setSelectedModel] = useState<string>(() => {
    const loaded = loadState();
    return loaded.selectedModel || DEFAULT_MODEL;
  });
  
  const [maxTokens, setMaxTokens] = useState<number>(() => {
    const loaded = loadState();
    return loaded.maxTokens || DEFAULT_MAX_TOKENS;
  });
  
  const [temperature, setTemperature] = useState<number>(() => {
    const loaded = loadState();
    return loaded.temperature || DEFAULT_TEMPERATURE;
  });
  
  const [isGenerating, setIsGenerating] = useState(false);
  
  // Persist state changes to localStorage
  useEffect(() => {
    saveState({
      messages,
      selectedModel,
      maxTokens,
      temperature,
    });
  }, [messages, selectedModel, maxTokens, temperature]);
  
  const addMessage = (message: Message) => {
    setMessages(prev => [...prev, message]);
  };
  
  const updateLastMessage = (content: string) => {
    setMessages(prev => {
      const newMessages = [...prev];
      if (newMessages.length > 0) {
        newMessages[newMessages.length - 1] = {
          ...newMessages[newMessages.length - 1],
          content,
        };
      }
      return newMessages;
    });
  };
  
  const clearMessages = () => {
    setMessages([]);
  };
  
  return {
    messages,
    selectedModel,
    maxTokens,
    temperature,
    isGenerating,
    setSelectedModel,
    setMaxTokens,
    setTemperature,
    setIsGenerating,
    addMessage,
    updateLastMessage,
    clearMessages,
  };
}

