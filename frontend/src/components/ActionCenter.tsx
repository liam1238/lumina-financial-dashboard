import { Alert, Card, CardContent, Grid, Skeleton, Typography } from '@mui/material';

import { useInsights, useViolations } from '@/api/hooks';

import InsightPanel from './InsightPanel';
import ViolationsList from './ViolationsList';

interface ActionCenterProps {
  clientId: string;
}

function ActionCenterSkeleton() {
  return (
    <Grid container spacing={3}>
      <Grid item xs={12} md={6}>
        <Skeleton variant="text" width={120} height={32} sx={{ mb: 2 }} />
        <Skeleton variant="rectangular" height={80} sx={{ mb: 2, borderRadius: 1 }} />
        <Skeleton variant="rectangular" height={80} sx={{ borderRadius: 1 }} />
      </Grid>
      <Grid item xs={12} md={6}>
        <Skeleton variant="rectangular" height={320} sx={{ borderRadius: 1 }} />
      </Grid>
    </Grid>
  );
}

export default function ActionCenter({ clientId }: ActionCenterProps) {
  const {
    data: violations,
    isLoading: violationsLoading,
    isError: violationsError,
  } = useViolations(clientId);

  const {
    data: insight,
    isLoading: insightsLoading,
    isError: insightsError,
  } = useInsights(clientId);

  const isLoading = violationsLoading || insightsLoading;

  if (isLoading) {
    return <ActionCenterSkeleton />;
  }

  if (violationsError && insightsError) {
    return (
      <Alert severity="error">
        Failed to load violations and insights. Ensure the backend is running.
      </Alert>
    );
  }

  if (violationsError) {
    return (
      <Alert severity="error">
        Failed to load compliance violations for this client.
      </Alert>
    );
  }

  if (insightsError) {
    return (
      <Grid container spacing={3}>
        <Grid item xs={12} md={6}>
          <ViolationsList violations={violations ?? []} />
        </Grid>
        <Grid item xs={12} md={6}>
          <Alert severity="error">
            Failed to load portfolio insights for this client.
          </Alert>
        </Grid>
      </Grid>
    );
  }

  if (!insight) {
    return (
      <Card variant="outlined">
        <CardContent sx={{ textAlign: 'center', py: 4 }}>
          <Typography color="text.secondary">
            No insight data available for this client.
          </Typography>
        </CardContent>
      </Card>
    );
  }

  return (
    <Grid container spacing={3}>
      <Grid item xs={12} md={6}>
        <ViolationsList violations={violations ?? []} />
      </Grid>
      <Grid item xs={12} md={6}>
        <InsightPanel insight={insight} />
      </Grid>
    </Grid>
  );
}
