// API Types
export interface Job {
  id: string;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  target_language: 'hindi' | 'tamil' | 'telugu';
  current_stage?: string;
  progress_percentage: number;
  created_at: string;
  completed_at?: string;
  error_message?: string;
  output_file_path?: string;
}

export interface ModelStatus {
  name: string;
  is_loaded: boolean;
  load_time?: number;
  memory_usage_mb: number;
  last_used?: string;
  error_message?: string;
  health_score: number;
}

export interface SystemResources {
  cpu_percent: number;
  memory_percent: number;
  memory_available_gb: number;
  gpu_available: boolean;
  gpu_memory_used_mb: number;
  gpu_memory_total_mb: number;
  disk_space_gb: number;
}

export interface HealthCheckResponse {
  timestamp: string;
  overall_health_score: number;
  system_resources: SystemResources;
  model_health: Record<string, ModelStatus>;
  issues: string[];
  recommendations: string[];
}

// Component Props Types
export interface VideoUploadProps {
  onFileSelect: (file: File) => void;
  acceptedFormats: string[];
  maxFileSize: number;
}

export interface LanguageSelectorProps {
  availableLanguages: string[];
  onLanguageChange: (language: string) => void;
  selectedLanguage?: string;
}

export interface ProcessingProgressProps {
  jobId: string;
  onComplete: (job: Job) => void;
  onError: (error: string) => void;
}

export interface ResultsPanelProps {
  completedJobs: Job[];
  onDownload: (jobId: string) => void;
}

// API Response Types
export interface ApiResponse<T> {
  data?: T;
  error?: string;
  message?: string;
}

export interface UploadResponse {
  id: string;
  status: string;
  target_language: string;
  progress_percentage: number;
  created_at: string;
}

// Error Types
export interface ApiError {
  message: string;
  status?: number;
  details?: any;
}