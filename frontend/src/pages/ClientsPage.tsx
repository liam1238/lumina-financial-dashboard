import SearchIcon from '@mui/icons-material/Search';
import {
  Alert,
  Box,
  Chip,
  FormControl,
  Grid,
  InputAdornment,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Skeleton,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from '@mui/material';
import { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';

import { useClients } from '@/api/hooks';
import StatCard from '@/components/StatCard';
import type { ClientSummary } from '@/types/portfolio';
import { formatCurrency } from '@/utils/format';

type SortField = 'client_id' | 'portfolio_value' | 'error' | 'warning';

function computeKpis(clients: ClientSummary[]) {
  return {
    totalClients: clients.length,
    totalPortfolioValue: clients.reduce((sum, c) => sum + c.portfolio_value, 0),
    totalErrors: clients.reduce((sum, c) => sum + c.violation_counts.error, 0),
    totalWarnings: clients.reduce((sum, c) => sum + c.violation_counts.warning, 0),
  };
}

function sortClients(clients: ClientSummary[], field: SortField): ClientSummary[] {
  return [...clients].sort((a, b) => {
    switch (field) {
      case 'client_id':
        return a.client_id.localeCompare(b.client_id);
      case 'portfolio_value':
        return b.portfolio_value - a.portfolio_value;
      case 'error':
        return b.violation_counts.error - a.violation_counts.error;
      case 'warning':
        return b.violation_counts.warning - a.violation_counts.warning;
      default:
        return 0;
    }
  });
}

function ClientsPageSkeleton() {
  return (
    <Box>
      <Skeleton variant="text" width={160} height={48} sx={{ mb: 1 }} />
      <Skeleton variant="text" width="60%" sx={{ mb: 3 }} />
      <Grid container spacing={2} sx={{ mb: 3 }}>
        {[0, 1, 2, 3].map((i) => (
          <Grid item xs={12} sm={6} md={3} key={i}>
            <Skeleton variant="rectangular" height={100} sx={{ borderRadius: 1 }} />
          </Grid>
        ))}
      </Grid>
      <Skeleton variant="rectangular" height={56} sx={{ mb: 2, borderRadius: 1 }} />
      <Skeleton variant="rectangular" height={280} sx={{ borderRadius: 1 }} />
    </Box>
  );
}

export default function ClientsPage() {
  const navigate = useNavigate();
  const { data: clients, isLoading, isError } = useClients();
  const [search, setSearch] = useState('');
  const [sortField, setSortField] = useState<SortField>('client_id');

  const filteredClients = useMemo(() => {
    const list = clients ?? [];
    const query = search.trim().toLowerCase();
    const filtered = query
      ? list.filter((c) => c.client_id.toLowerCase().includes(query))
      : list;
    return sortClients(filtered, sortField);
  }, [clients, search, sortField]);

  const kpis = useMemo(() => computeKpis(clients ?? []), [clients]);

  if (isLoading) {
    return <ClientsPageSkeleton />;
  }

  if (isError) {
    return (
      <Alert severity="error" sx={{ mt: 1 }}>
        Failed to load clients. Ensure the backend is running and try refreshing the page.
      </Alert>
    );
  }

  const hasClients = (clients ?? []).length > 0;
  const hasFilteredResults = filteredClients.length > 0;

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Clients
      </Typography>
      <Typography variant="body1" color="text.secondary" paragraph>
        Select a client to view portfolio details and compliance actions.
      </Typography>

      {hasClients && (
        <Grid container spacing={2} sx={{ mb: 3 }}>
          <Grid item xs={12} sm={6} md={3}>
            <StatCard label="Total Clients" value={kpis.totalClients} />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <StatCard
              label="Total Portfolio Value"
              value={formatCurrency(kpis.totalPortfolioValue)}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <StatCard
              label="Total Errors"
              value={kpis.totalErrors}
              color={kpis.totalErrors > 0 ? 'error.main' : 'text.primary'}
            />
          </Grid>
          <Grid item xs={12} sm={6} md={3}>
            <StatCard
              label="Total Warnings"
              value={kpis.totalWarnings}
              color={kpis.totalWarnings > 0 ? 'warning.main' : 'text.primary'}
            />
          </Grid>
        </Grid>
      )}

      {hasClients && (
        <Box
          sx={{
            display: 'flex',
            flexDirection: { xs: 'column', sm: 'row' },
            gap: 2,
            mb: 2,
          }}
        >
          <TextField
            size="small"
            placeholder="Search by client ID"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            sx={{ flex: 1, maxWidth: { sm: 320 } }}
            InputProps={{
              startAdornment: (
                <InputAdornment position="start">
                  <SearchIcon fontSize="small" color="action" />
                </InputAdornment>
              ),
            }}
          />
          <FormControl size="small" sx={{ minWidth: 200 }}>
            <InputLabel id="clients-sort-label">Sort by</InputLabel>
            <Select
              labelId="clients-sort-label"
              label="Sort by"
              value={sortField}
              onChange={(e) => setSortField(e.target.value as SortField)}
            >
              <MenuItem value="client_id">Client ID</MenuItem>
              <MenuItem value="portfolio_value">Portfolio Value</MenuItem>
              <MenuItem value="error">Error Count</MenuItem>
              <MenuItem value="warning">Warning Count</MenuItem>
            </Select>
          </FormControl>
        </Box>
      )}

      {!hasClients && (
        <Paper variant="outlined" sx={{ py: 6, px: 3, textAlign: 'center' }}>
          <Typography variant="h6" gutterBottom>
            No clients yet
          </Typography>
          <Typography color="text.secondary">
            Upload transactions to populate the client list.
          </Typography>
        </Paper>
      )}

      {hasClients && !hasFilteredResults && (
        <Paper variant="outlined" sx={{ py: 4, px: 3, textAlign: 'center' }}>
          <Typography color="text.secondary">
            No clients match &ldquo;{search.trim()}&rdquo;.
          </Typography>
        </Paper>
      )}

      {hasFilteredResults && (
        <TableContainer component={Paper} variant="outlined">
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Client ID</TableCell>
                <TableCell align="right">Portfolio Value</TableCell>
                <TableCell align="right">Holdings</TableCell>
                <TableCell align="center">Errors</TableCell>
                <TableCell align="center">Warnings</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {filteredClients.map((client) => (
                <TableRow
                  key={client.client_id}
                  hover
                  sx={{ cursor: 'pointer' }}
                  onClick={() => navigate(`/clients/${client.client_id}`)}
                >
                  <TableCell>
                    <Typography fontWeight={600}>{client.client_id}</Typography>
                  </TableCell>
                  <TableCell align="right">
                    {formatCurrency(client.portfolio_value)}
                  </TableCell>
                  <TableCell align="right">{client.holdings_count}</TableCell>
                  <TableCell align="center">
                    <Chip
                      label={client.violation_counts.error}
                      color={client.violation_counts.error > 0 ? 'error' : 'default'}
                      size="small"
                      variant={client.violation_counts.error > 0 ? 'filled' : 'outlined'}
                    />
                  </TableCell>
                  <TableCell align="center">
                    <Chip
                      label={client.violation_counts.warning}
                      color={client.violation_counts.warning > 0 ? 'warning' : 'default'}
                      size="small"
                      variant={client.violation_counts.warning > 0 ? 'filled' : 'outlined'}
                    />
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      )}
    </Box>
  );
}
