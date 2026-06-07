export interface RowError {
  row: number;
  transaction_id?: string | null;
  reason: string;
}

export interface UploadReport {
  processed: number;
  inserted: number;
  skipped: number;
  errors: RowError[];
}
