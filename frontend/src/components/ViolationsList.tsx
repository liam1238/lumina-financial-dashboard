import CheckCircleOutlineIcon from '@mui/icons-material/CheckCircleOutline';
import { Alert, AlertTitle, Box, Stack, Typography } from '@mui/material';

import type { Violation } from '@/types/violations';

interface ViolationsListProps {
  violations: Violation[];
}

function violationTitle(type: Violation['type']): string {
  switch (type) {
    case 'SHORT_SELLING':
      return 'Short Selling';
    case 'CONCENTRATION_RISK':
      return 'Concentration Risk';
    case 'DAY_TRADING':
      return 'Day Trading';
    default:
      return type;
  }
}

export default function ViolationsList({ violations }: ViolationsListProps) {
  if (violations.length === 0) {
    return (
      <Alert severity="success" icon={<CheckCircleOutlineIcon />}>
        No violations found
      </Alert>
    );
  }

  return (
    <Stack spacing={2}>
      <Typography variant="h6">Violations</Typography>
      {violations.map((violation, index) => (
        <Alert
          key={`${violation.type}-${violation.isin ?? ''}-${index}`}
          severity={violation.severity === 'error' ? 'error' : 'warning'}
          variant={violation.severity === 'error' ? 'filled' : 'standard'}
          sx={
            violation.severity === 'error'
              ? { fontWeight: 500 }
              : undefined
          }
        >
          <AlertTitle>{violationTitle(violation.type)}</AlertTitle>
          {violation.message}
          {violation.isin && (
            <Box component="span" sx={{ display: 'block', mt: 0.5, opacity: 0.85 }}>
              ISIN: {violation.isin}
            </Box>
          )}
        </Alert>
      ))}
    </Stack>
  );
}
