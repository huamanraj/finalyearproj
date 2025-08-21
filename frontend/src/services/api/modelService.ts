import apiClient from './apiClient';
import { HealthCheckResponse, ModelStatus, SystemResources } from '../../types';

class ModelService {
  async checkHealth(): Promise<HealthCheckResponse> {
    return apiClient.post<HealthCheckResponse>('/api/models/health');
  }

  async getStatus(): Promise<Record<string, ModelStatus>> {
    const response = await apiClient.get<{ models: Record<string, ModelStatus> }>('/api/models/status');
    return response.models;
  }

  async getSystemResources(): Promise<SystemResources> {
    return apiClient.get<SystemResources>('/api/models/resources');
  }

  async loadModel(modelName: string): Promise<{ message: string }> {
    return apiClient.post<{ message: string }>(`/api/models/load/${modelName}`);
  }

  async unloadModel(modelName: string): Promise<{ message: string }> {
    return apiClient.post<{ message: string }>(`/api/models/unload/${modelName}`);
  }

  async loadAllModels(): Promise<{
    message: string;
    successful: string[];
    failed: string[];
    results: Record<string, boolean>;
  }> {
    return apiClient.post('/api/models/load-all');
  }

  async unloadAllModels(): Promise<{
    message: string;
    successful: string[];
    failed: string[];
    results: Record<string, boolean>;
  }> {
    return apiClient.post('/api/models/unload-all');
  }

  async autoManageModels(): Promise<{ message: string }> {
    return apiClient.post<{ message: string }>('/api/models/auto-manage');
  }

  async getDownloadInstructions(): Promise<Record<string, {
    description: string;
    command: string;
    size: string;
    location: string;
  }>> {
    return apiClient.get('/api/models/download-instructions');
  }

  // Helper methods for model management
  getModelDisplayName(modelName: string): string {
    const displayNames: Record<string, string> = {
      'whisper-small': 'Whisper (Speech Recognition)',
      'indictrans2-en-indic-1B': 'IndictTrans2 (Translation)',
      'indic-tts-hindi': 'Indic TTS (Hindi)',
      'indic-tts-tamil': 'Indic TTS (Tamil)',
      'indic-tts-telugu': 'Indic TTS (Telugu)',
    };
    
    return displayNames[modelName] || modelName;
  }

  getModelCategory(modelName: string): string {
    if (modelName.includes('whisper')) return 'Speech Recognition';
    if (modelName.includes('indictrans')) return 'Translation';
    if (modelName.includes('tts')) return 'Text-to-Speech';
    return 'Other';
  }

  formatMemoryUsage(memoryMB: number): string {
    if (memoryMB < 1024) {
      return `${Math.round(memoryMB)} MB`;
    }
    return `${(memoryMB / 1024).toFixed(1)} GB`;
  }

  getHealthScoreColor(score: number): 'success' | 'warning' | 'error' {
    if (score >= 0.8) return 'success';
    if (score >= 0.5) return 'warning';
    return 'error';
  }

  getHealthScoreText(score: number): string {
    if (score >= 0.9) return 'Excellent';
    if (score >= 0.8) return 'Good';
    if (score >= 0.6) return 'Fair';
    if (score >= 0.4) return 'Poor';
    return 'Critical';
  }
}

const modelService = new ModelService();
export default modelService;