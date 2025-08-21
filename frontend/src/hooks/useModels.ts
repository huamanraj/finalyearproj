import { useQuery, useMutation, useQueryClient } from 'react-query';
import { modelService } from '../services';
import { HealthCheckResponse, ModelStatus, SystemResources } from '../types';

export function useModelHealth() {
  return useQuery<HealthCheckResponse>('modelHealth', modelService.checkHealth, {
    refetchInterval: 30000, // Refetch every 30 seconds
  });
}

export function useModelStatus() {
  return useQuery<Record<string, ModelStatus>>('modelStatus', modelService.getStatus, {
    refetchInterval: 10000, // Refetch every 10 seconds
  });
}

export function useSystemResources() {
  return useQuery<SystemResources>('systemResources', modelService.getSystemResources, {
    refetchInterval: 5000, // Refetch every 5 seconds
  });
}

export function useLoadModel() {
  const queryClient = useQueryClient();

  return useMutation(modelService.loadModel, {
    onSuccess: () => {
      queryClient.invalidateQueries('modelStatus');
      queryClient.invalidateQueries('modelHealth');
    },
  });
}

export function useUnloadModel() {
  const queryClient = useQueryClient();

  return useMutation(modelService.unloadModel, {
    onSuccess: () => {
      queryClient.invalidateQueries('modelStatus');
      queryClient.invalidateQueries('modelHealth');
    },
  });
}

export function useLoadAllModels() {
  const queryClient = useQueryClient();

  return useMutation(modelService.loadAllModels, {
    onSuccess: () => {
      queryClient.invalidateQueries('modelStatus');
      queryClient.invalidateQueries('modelHealth');
    },
  });
}

export function useUnloadAllModels() {
  const queryClient = useQueryClient();

  return useMutation(modelService.unloadAllModels, {
    onSuccess: () => {
      queryClient.invalidateQueries('modelStatus');
      queryClient.invalidateQueries('modelHealth');
    },
  });
}