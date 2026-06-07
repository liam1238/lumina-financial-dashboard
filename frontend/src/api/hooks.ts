import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import * as api from './client';

export function useClients() {
  return useQuery({
    queryKey: ['clients'],
    queryFn: api.getClients,
  });
}

export function usePortfolio(clientId: string) {
  return useQuery({
    queryKey: ['portfolio', clientId],
    queryFn: () => api.getPortfolio(clientId),
    enabled: Boolean(clientId),
  });
}

export function useViolations(clientId: string) {
  return useQuery({
    queryKey: ['violations', clientId],
    queryFn: () => api.getViolations(clientId),
    enabled: Boolean(clientId),
  });
}

export function useInsights(clientId: string) {
  return useQuery({
    queryKey: ['insights', clientId],
    queryFn: () => api.getInsights(clientId),
    enabled: Boolean(clientId),
  });
}

export function useUploadMutation() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: api.uploadTransactions,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['clients'] });
    },
  });
}
