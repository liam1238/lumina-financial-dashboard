import {
  Paper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from '@mui/material';

import type { RowError } from '@/types/transactions';

interface UploadErrorsTableProps {
  errors: RowError[];
  duplicateOnly?: boolean;
}

export default function UploadErrorsTable({
  errors,
  duplicateOnly = false,
}: UploadErrorsTableProps) {
  if (errors.length === 0) {
    return null;
  }

  return (
    <Paper variant="outlined" sx={{ mt: 3 }}>
      <Typography variant="h6" sx={{ p: 2, pb: 0 }}>
        {duplicateOnly ? 'Duplicate Transactions' : 'Upload Errors'}
      </Typography>
      <TableContainer>
        <Table size="small">
          <TableHead>
            <TableRow>
              <TableCell>Row</TableCell>
              <TableCell>Transaction ID</TableCell>
              <TableCell>Reason</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {errors.map((error) => (
              <TableRow key={`${error.row}-${error.transaction_id ?? 'unknown'}`}>
                <TableCell>{error.row}</TableCell>
                <TableCell>{error.transaction_id ?? '—'}</TableCell>
                <TableCell>{error.reason}</TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </Paper>
  );
}
