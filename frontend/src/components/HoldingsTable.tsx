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

import type { Holding } from '@/types/portfolio';
import { formatCurrency, formatNumber, pnlColor } from '@/utils/format';

interface HoldingsTableProps {
  holdings: Holding[];
}

export default function HoldingsTable({ holdings }: HoldingsTableProps) {
  if (holdings.length === 0) {
    return (
      <Typography color="text.secondary" sx={{ py: 4, textAlign: 'center' }}>
        No holdings found for this client.
      </Typography>
    );
  }

  return (
    <TableContainer component={Paper} variant="outlined">
      <Table size="small">
        <TableHead>
          <TableRow>
            <TableCell>ISIN</TableCell>
            <TableCell align="right">Quantity</TableCell>
            <TableCell align="right">Avg Cost</TableCell>
            <TableCell align="right">Market Price</TableCell>
            <TableCell align="right">Market Value</TableCell>
            <TableCell align="right">Realized P&amp;L</TableCell>
            <TableCell align="right">Unrealized P&amp;L</TableCell>
          </TableRow>
        </TableHead>
        <TableBody>
          {holdings.map((holding) => (
            <TableRow key={holding.isin} hover>
              <TableCell>{holding.isin}</TableCell>
              <TableCell align="right">{formatNumber(holding.quantity, 0)}</TableCell>
              <TableCell align="right">{formatCurrency(holding.average_cost)}</TableCell>
              <TableCell align="right">{formatCurrency(holding.market_price)}</TableCell>
              <TableCell align="right">{formatCurrency(holding.market_value)}</TableCell>
              <TableCell align="right" sx={{ color: pnlColor(holding.realized_pnl) }}>
                {formatCurrency(holding.realized_pnl)}
              </TableCell>
              <TableCell align="right" sx={{ color: pnlColor(holding.unrealized_pnl) }}>
                {formatCurrency(holding.unrealized_pnl)}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
