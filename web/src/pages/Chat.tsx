/**
 * Main chat page component.
 */

import { useEffect, useRef } from 'react';
import { useChatStore } from '../state/useChatStore';
import { streamChatCompletion } from '../api/client';
import ModelSelector from '../components/ModelSelector';
import ChatMessage from '../components/ChatMessage';
import ChatInput from '../components/ChatInput';
import type { Message } from '../types';

export default function Chat() {
  const {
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
  } = useChatStore();
  
  const messagesEndRef = useRef<HTMLDivElement>(null);
  
  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);
  
  const handleSend = async (content: string) => {
    // Add user message
    const userMessage: Message = { role: 'user', content };
    addMessage(userMessage);
    
    // Add empty assistant message that will be filled by streaming
    const assistantMessage: Message = { role: 'assistant', content: '' };
    addMessage(assistantMessage);
    
    setIsGenerating(true);
    
    try {
      let accumulatedContent = '';
      
      await streamChatCompletion(
        {
          model: selectedModel,
          messages: [...messages, userMessage],
          max_tokens: maxTokens,
          temperature: temperature,
        },
        // onDelta - called for each token
        (text: string) => {
          accumulatedContent += text;
          updateLastMessage(accumulatedContent);
        },
        // onDone
        () => {
          setIsGenerating(false);
        },
        // onError
        (error: Error) => {
          console.error('Streaming error:', error);
          updateLastMessage(`Error: ${error.message}`);
          setIsGenerating(false);
        }
      );
    } catch (error) {
      console.error('Failed to send message:', error);
      updateLastMessage(`Error: ${error instanceof Error ? error.message : 'Unknown error'}`);
      setIsGenerating(false);
    }
  };
  
  const handleClear = () => {
    if (confirm('Clear all messages?')) {
      clearMessages();
    }
  };
  
  return (
    <div className="flex flex-col h-screen max-w-6xl mx-auto">
      {/* Header */}
      <div className="bg-white border-b border-gray-200 p-4">
        <h1 className="text-2xl font-bold text-gray-900 mb-4">Local LLM Chat</h1>
        
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {/* Model Selection */}
          <ModelSelector
            selectedModel={selectedModel}
            onModelChange={setSelectedModel}
            disabled={isGenerating}
          />
          
          {/* Parameters */}
          <div className="space-y-2">
            <div className="flex items-center gap-2">
              <label htmlFor="max-tokens" className="text-sm font-medium text-gray-700 w-32">
                Max Tokens:
              </label>
              <input
                id="max-tokens"
                type="number"
                value={maxTokens}
                onChange={(e) => setMaxTokens(Number(e.target.value))}
                disabled={isGenerating}
                min={1}
                max={4096}
                className="flex-1 rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 disabled:bg-gray-100 text-sm"
              />
            </div>
            
            <div className="flex items-center gap-2">
              <label htmlFor="temperature" className="text-sm font-medium text-gray-700 w-32">
                Temperature:
              </label>
              <input
                id="temperature"
                type="number"
                value={temperature}
                onChange={(e) => setTemperature(Number(e.target.value))}
                disabled={isGenerating}
                min={0}
                max={2}
                step={0.1}
                className="flex-1 rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 disabled:bg-gray-100 text-sm"
              />
            </div>
          </div>
        </div>
        
        {/* Action Buttons */}
        <div className="mt-4 flex justify-end">
          <button
            onClick={handleClear}
            disabled={isGenerating || messages.length === 0}
            className="px-4 py-2 text-sm text-gray-700 hover:text-gray-900 disabled:text-gray-400 disabled:cursor-not-allowed"
          >
            Clear Chat
          </button>
        </div>
      </div>
      
      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 bg-gray-50">
        {messages.length === 0 ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-center text-gray-500">
              <p className="text-lg mb-2">No messages yet</p>
              <p className="text-sm">Send a message to start chatting with the LLM</p>
            </div>
          </div>
        ) : (
          <>
            {messages.map((message, index) => (
              <ChatMessage key={index} message={message} />
            ))}
            <div ref={messagesEndRef} />
          </>
        )}
      </div>
      
      {/* Input */}
      <div className="bg-white border-t border-gray-200 p-4">
        <ChatInput onSend={handleSend} disabled={isGenerating} />
        
        {isGenerating && (
          <div className="mt-2 text-sm text-gray-500 flex items-center gap-2">
            <div className="animate-pulse">●</div>
            Generating response...
          </div>
        )}
      </div>
    </div>
  );
}

