import type { UploadReport } from '@/types/transactions';

export function isDuplicateReason(reason: string): boolean {
  return /duplicate/i.test(reason);
}

/** True when every skipped row failed only because of duplicate transaction IDs. */
export function isDuplicateOnlyUpload(report: UploadReport): boolean {
  return (
    report.inserted === 0 &&
    report.skipped > 0 &&
    report.errors.length > 0 &&
    report.errors.every((error) => isDuplicateReason(error.reason))
  );
}
