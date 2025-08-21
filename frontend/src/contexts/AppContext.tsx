import React, { createContext, useContext, useReducer, ReactNode } from 'react';

// Types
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

export interface AppState {
  jobs: Job[];
  currentJob: Job | null;
  isUploading: boolean;
  uploadProgress: number;
  error: string | null;
}

// Actions
type AppAction =
  | { type: 'SET_JOBS'; payload: Job[] }
  | { type: 'ADD_JOB'; payload: Job }
  | { type: 'UPDATE_JOB'; payload: Job }
  | { type: 'SET_CURRENT_JOB'; payload: Job | null }
  | { type: 'SET_UPLOADING'; payload: boolean }
  | { type: 'SET_UPLOAD_PROGRESS'; payload: number }
  | { type: 'SET_ERROR'; payload: string | null }
  | { type: 'CLEAR_ERROR' };

// Initial state
const initialState: AppState = {
  jobs: [],
  currentJob: null,
  isUploading: false,
  uploadProgress: 0,
  error: null,
};

// Reducer
function appReducer(state: AppState, action: AppAction): AppState {
  switch (action.type) {
    case 'SET_JOBS':
      return {
        ...state,
        jobs: action.payload,
      };
    
    case 'ADD_JOB':
      return {
        ...state,
        jobs: [action.payload, ...state.jobs],
      };
    
    case 'UPDATE_JOB':
      return {
        ...state,
        jobs: state.jobs.map(job =>
          job.id === action.payload.id ? action.payload : job
        ),
        currentJob: state.currentJob?.id === action.payload.id ? action.payload : state.currentJob,
      };
    
    case 'SET_CURRENT_JOB':
      return {
        ...state,
        currentJob: action.payload,
      };
    
    case 'SET_UPLOADING':
      return {
        ...state,
        isUploading: action.payload,
      };
    
    case 'SET_UPLOAD_PROGRESS':
      return {
        ...state,
        uploadProgress: action.payload,
      };
    
    case 'SET_ERROR':
      return {
        ...state,
        error: action.payload,
      };
    
    case 'CLEAR_ERROR':
      return {
        ...state,
        error: null,
      };
    
    default:
      return state;
  }
}

// Context
interface AppContextType {
  state: AppState;
  dispatch: React.Dispatch<AppAction>;
}

const AppContext = createContext<AppContextType | undefined>(undefined);

// Provider
interface AppProviderProps {
  children: ReactNode;
}

export function AppProvider({ children }: AppProviderProps) {
  const [state, dispatch] = useReducer(appReducer, initialState);

  return (
    <AppContext.Provider value={{ state, dispatch }}>
      {children}
    </AppContext.Provider>
  );
}

// Hook
export function useApp() {
  const context = useContext(AppContext);
  if (context === undefined) {
    throw new Error('useApp must be used within an AppProvider');
  }
  return context;
}