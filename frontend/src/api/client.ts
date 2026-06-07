import axios from 'axios';

import type { Insight } from '@/types/insights';
import type { ClientSummary, Portfolio } from '@/types/portfolio';
import type { UploadReport } from '@/types/transactions';
import type { Violation } from '@/types/violations';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? '/api',
});

export async function uploadTransactions(file: File): Promise<UploadReport> {
  const formData = new FormData();
  formData.append('file', file);
  const { data } = await api.post<UploadReport>('/transactions/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  });
  return data;
}

export async function getClients(): Promise<ClientSummary[]> {
  const { data } = await api.get<ClientSummary[]>('/clients');
  return data;
}

export async function getPortfolio(clientId: string): Promise<Portfolio> {
  const { data } = await api.get<Portfolio>(`/clients/${clientId}/portfolio`);
  return data;
}

export async function getViolations(clientId: string): Promise<Violation[]> {
  const { data } = await api.get<Violation[]>(`/clients/${clientId}/violations`);
  return data;
}

export async function getInsights(clientId: string): Promise<Insight> {
  const { data } = await api.get<Insight>(`/clients/${clientId}/insights`);
  return data;
}
