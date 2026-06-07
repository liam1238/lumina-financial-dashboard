export type ViolationType =
  | 'SHORT_SELLING'
  | 'CONCENTRATION_RISK'
  | 'DAY_TRADING';

export type Severity = 'error' | 'warning';

export interface Violation {
  type: ViolationType;
  severity: Severity;
  isin?: string | null;
  message: string;
  details?: Record<string, unknown> | null;
}
