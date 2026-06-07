export interface Insight {
  client_id: string;
  provider: 'openai' | 'mock';
  health_score: number;
  summary: string;
  risk_observations: string[];
  suggested_actions: string[];
}
