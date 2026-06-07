import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import {
  Alert,
  Box,
  Button,
  Grid,
  Paper,
  Skeleton,
  Tab,
  Tabs,
  Typography,
} from '@mui/material';
import { useState } from 'react';
import { Link, useParams } from 'react-router-dom';

import { usePortfolio } from '@/api/hooks';
import ActionCenter from '@/components/ActionCenter';
import HoldingsTable from '@/components/HoldingsTable';
import StatCard from '@/components/StatCard';
import { formatCurrency, pnlColor } from '@/utils/format';

function PortfolioPageSkeleton() {
  return (
    <Box>
      <Skeleton variant="rectangular" width={160} height={36} sx={{ mb: 2, borderRadius: 1 }} />
      <Skeleton variant="text" width={200} height={48} sx={{ mb: 3 }} />
      <Grid container spacing={2} sx={{ mb: 3 }}>
        {[0, 1, 2].map((i) => (
          <Grid item xs={12} md={4} key={i}>
            <Skeleton variant="rectangular" height={100} sx={{ borderRadius: 1 }} />
          </Grid>
        ))}
      </Grid>
      <Skeleton variant="rectangular" width={240} height={48} sx={{ mb: 2, borderRadius: 1 }} />
      <Skeleton variant="rectangular" height={240} sx={{ borderRadius: 1 }} />
    </Box>
  );
}

export default function PortfolioPage() {
  const { id } = useParams<{ id: string }>();
  const clientId = id ?? '';
  const [tab, setTab] = useState(0);

  const { data: portfolio, isLoading, isError } = usePortfolio(clientId);

  if (!clientId) {
    return (
      <Alert severity="error" sx={{ mt: 1 }}>
        Invalid client ID. Return to the clients list and select a valid client.
      </Alert>
    );
  }

  if (isLoading) {
    return <PortfolioPageSkeleton />;
  }

  if (isError || !portfolio) {
    return (
      <Box>
        <Button
          component={Link}
          to="/clients"
          startIcon={<ArrowBackIcon />}
          sx={{ mb: 2 }}
        >
          Back to Clients
        </Button>
        <Alert severity="error">
          Failed to load portfolio for client {clientId}. The client may not exist or the
          backend may be unavailable.
        </Alert>
      </Box>
    );
  }

  return (
    <Box>
      <Button
        component={Link}
        to="/clients"
        startIcon={<ArrowBackIcon />}
        sx={{ mb: 2 }}
      >
        Back to Clients
      </Button>

      <Typography variant="h4" gutterBottom>
        Client {portfolio.client_id}
      </Typography>

      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid item xs={12} md={4}>
          <StatCard
            label="Total Market Value"
            value={formatCurrency(portfolio.total_market_value)}
          />
        </Grid>
        <Grid item xs={12} md={4}>
          <StatCard
            label="Total Realized P&L"
            value={formatCurrency(portfolio.total_realized_pnl)}
            color={pnlColor(portfolio.total_realized_pnl)}
          />
        </Grid>
        <Grid item xs={12} md={4}>
          <StatCard
            label="Total Unrealized P&L"
            value={formatCurrency(portfolio.total_unrealized_pnl)}
            color={pnlColor(portfolio.total_unrealized_pnl)}
          />
        </Grid>
      </Grid>

      <Tabs value={tab} onChange={(_, value) => setTab(value)} sx={{ mb: 2 }}>
        <Tab label="Holdings" />
        <Tab label="Action Center" />
      </Tabs>

      {tab === 0 &&
        (portfolio.holdings.length === 0 ? (
          <Paper variant="outlined" sx={{ py: 5, px: 3, textAlign: 'center' }}>
            <Typography variant="h6" gutterBottom>
              No holdings
            </Typography>
            <Typography color="text.secondary">
              This client has no open positions. Upload transactions to build a portfolio.
            </Typography>
          </Paper>
        ) : (
          <HoldingsTable holdings={portfolio.holdings} />
        ))}
      {tab === 1 && <ActionCenter clientId={clientId} />}
    </Box>
  );
}
