import CloudUploadIcon from '@mui/icons-material/CloudUpload';
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Grid,
  Paper,
  Snackbar,
  Typography,
} from '@mui/material';
import { useRef, useState } from 'react';

import { useUploadMutation } from '@/api/hooks';
import StatCard from '@/components/StatCard';
import UploadErrorsTable from '@/components/UploadErrorsTable';
import type { UploadReport } from '@/types/transactions';
import { isDuplicateOnlyUpload } from '@/utils/uploadReport';

type SnackbarSeverity = 'success' | 'error' | 'info';

function uploadSnackbar(report: UploadReport): { message: string; severity: SnackbarSeverity } {
  if (isDuplicateOnlyUpload(report)) {
    return {
      message: 'Upload completed. All rows were skipped because they already exist.',
      severity: 'info',
    };
  }

  return {
    message: `Upload complete: ${report.inserted} inserted, ${report.skipped} skipped.`,
    severity: 'success',
  };
}

export default function UploadPage() {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const uploadMutation = useUploadMutation();
  const [report, setReport] = useState<UploadReport | null>(null);
  const [snackbar, setSnackbar] = useState<{
    open: boolean;
    message: string;
    severity: SnackbarSeverity;
  }>({ open: false, message: '', severity: 'success' });

  const duplicateOnly = report ? isDuplicateOnlyUpload(report) : false;

  const handleFileChange = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    if (!file.name.toLowerCase().endsWith('.xlsx')) {
      setSnackbar({
        open: true,
        message: 'Please select an .xlsx file.',
        severity: 'error',
      });
      return;
    }

    try {
      const result = await uploadMutation.mutateAsync(file);
      setReport(result);
      const feedback = uploadSnackbar(result);
      setSnackbar({ open: true, ...feedback });
    } catch {
      setSnackbar({
        open: true,
        message: 'Upload failed. Please check the file and try again.',
        severity: 'error',
      });
    } finally {
      if (fileInputRef.current) {
        fileInputRef.current.value = '';
      }
    }
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Transaction Upload
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Upload an Excel spreadsheet (.xlsx) to ingest client transactions.
      </Typography>

      <Button
        variant="contained"
        startIcon={
          uploadMutation.isPending ? (
            <CircularProgress size={20} color="inherit" />
          ) : (
            <CloudUploadIcon />
          )
        }
        component="label"
        disabled={uploadMutation.isPending}
        sx={{ mb: 3 }}
      >
        {uploadMutation.isPending ? 'Uploading…' : 'Select .xlsx File'}
        <input
          ref={fileInputRef}
          type="file"
          accept=".xlsx,application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
          hidden
          onChange={handleFileChange}
        />
      </Button>

      {uploadMutation.isPending && (
        <Paper variant="outlined" sx={{ py: 4, px: 3, mb: 3, textAlign: 'center' }}>
          <CircularProgress size={32} sx={{ mb: 2 }} />
          <Typography color="text.secondary">Processing spreadsheet…</Typography>
        </Paper>
      )}

      {report && !uploadMutation.isPending && (
        <>
          <Grid container spacing={2} sx={{ mb: 2 }}>
            <Grid item xs={12} sm={6} md={3}>
              <StatCard label="Processed" value={report.processed} />
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <StatCard label="Inserted" value={report.inserted} color="success.main" />
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              <StatCard label="Skipped" value={report.skipped} color="warning.main" />
            </Grid>
            <Grid item xs={12} sm={6} md={3}>
              {duplicateOnly ? (
                <StatCard
                  label="Duplicates"
                  value={report.errors.length}
                  color="info.main"
                />
              ) : (
                <StatCard
                  label="Errors"
                  value={report.errors.length}
                  color={report.errors.length > 0 ? 'error.main' : 'text.primary'}
                />
              )}
            </Grid>
          </Grid>
          <UploadErrorsTable errors={report.errors} duplicateOnly={duplicateOnly} />
        </>
      )}

      {!report && !uploadMutation.isPending && (
        <Paper variant="outlined" sx={{ py: 5, px: 3, textAlign: 'center' }}>
          <CloudUploadIcon sx={{ fontSize: 48, color: 'text.secondary', mb: 1 }} />
          <Typography variant="h6" gutterBottom>
            Ready to upload
          </Typography>
          <Typography color="text.secondary">
            Select an .xlsx file to ingest client transactions and populate the dashboard.
          </Typography>
        </Paper>
      )}

      <Snackbar
        open={snackbar.open}
        autoHideDuration={6000}
        onClose={() => setSnackbar((s) => ({ ...s, open: false }))}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert
          severity={snackbar.severity}
          onClose={() => setSnackbar((s) => ({ ...s, open: false }))}
          sx={{ width: '100%' }}
        >
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
}
