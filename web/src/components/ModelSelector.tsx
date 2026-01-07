/**
 * Model selector component - dropdown to choose LLM model.
 */

import { useEffect, useState } from 'react';
import { fetchModels } from '../api/client';
import type { ModelInfo } from '../types';

interface ModelSelectorProps {
  selectedModel: string;
  onModelChange: (model: string) => void;
  disabled?: boolean;
}

export default function ModelSelector({ selectedModel, onModelChange, disabled }: ModelSelectorProps) {
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showAll, setShowAll] = useState(false);
  
  useEffect(() => {
    loadModels();
  }, [showAll]);
  
  const loadModels = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await fetchModels(!showAll);
      setModels(response.models);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load models');
    } finally {
      setLoading(false);
    }
  };
  
  if (loading) {
    return (
      <div className="flex items-center gap-2">
        <label className="text-sm font-medium text-gray-700">Model:</label>
        <div className="text-sm text-gray-500">Loading...</div>
      </div>
    );
  }
  
  if (error) {
    return (
      <div className="flex items-center gap-2">
        <label className="text-sm font-medium text-gray-700">Model:</label>
        <div className="text-sm text-red-600">{error}</div>
      </div>
    );
  }
  
  const selectedModelInfo = models.find(m => m.name === selectedModel);
  
  return (
    <div className="space-y-2">
      <div className="flex items-center gap-2">
        <label htmlFor="model-select" className="text-sm font-medium text-gray-700">
          Model:
        </label>
        <select
          id="model-select"
          value={selectedModel}
          onChange={(e) => onModelChange(e.target.value)}
          disabled={disabled}
          className="flex-1 rounded-md border-gray-300 shadow-sm focus:border-blue-500 focus:ring-blue-500 disabled:bg-gray-100 disabled:cursor-not-allowed text-sm"
        >
          {models.map((model) => (
            <option key={model.name} value={model.name}>
              {model.name} {model.recommended ? '⭐' : ''}
            </option>
          ))}
        </select>
        <button
          type="button"
          onClick={() => setShowAll(!showAll)}
          className="text-xs text-blue-600 hover:text-blue-800 whitespace-nowrap"
        >
          {showAll ? 'Recommended only' : 'Show all'}
        </button>
      </div>
      
      {selectedModelInfo && (
        <div className="text-xs text-gray-600 space-y-1">
          <div>{selectedModelInfo.description}</div>
          <div className="text-gray-500">{selectedModelInfo.size}</div>
        </div>
      )}
    </div>
  );
}

