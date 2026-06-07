import {
  Box,
  Card,
  CardContent,
  Chip,
  LinearProgress,
  List,
  ListItem,
  ListItemText,
  Typography,
} from '@mui/material';

import type { Insight } from '@/types/insights';

interface InsightPanelProps {
  insight: Insight;
}

function healthScoreColor(score: number): 'success' | 'warning' | 'error' {
  if (score >= 75) return 'success';
  if (score >= 50) return 'warning';
  return 'error';
}

export default function InsightPanel({ insight }: InsightPanelProps) {
  const scoreColor = healthScoreColor(insight.health_score);

  return (
    <Card variant="outlined" sx={{ height: '100%' }}>
      <CardContent>
        <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 1 }}>
          <Typography variant="h6">Portfolio Insights</Typography>
          <Chip
            label={`Health Score: ${insight.health_score}`}
            color={scoreColor}
            size="small"
          />
        </Box>

        <Box sx={{ mb: 2 }}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', mb: 0.5 }}>
            <Typography variant="caption" color="text.secondary">
              Portfolio health
            </Typography>
            <Typography variant="caption" color="text.secondary">
              {insight.health_score}/100
            </Typography>
          </Box>
          <LinearProgress
            variant="determinate"
            value={insight.health_score}
            color={scoreColor}
            sx={{ height: 8, borderRadius: 1 }}
          />
        </Box>

        <Typography variant="body1" paragraph>
          {insight.summary}
        </Typography>

        <Typography variant="subtitle2" gutterBottom sx={{ mt: 2 }}>
          Risk Observations
        </Typography>
        {insight.risk_observations.length > 0 ? (
          <List dense disablePadding>
            {insight.risk_observations.map((observation) => (
              <ListItem key={observation} disablePadding sx={{ py: 0.25 }}>
                <ListItemText primary={`• ${observation}`} />
              </ListItem>
            ))}
          </List>
        ) : (
          <Typography variant="body2" color="text.secondary">
            None identified.
          </Typography>
        )}

        <Typography variant="subtitle2" gutterBottom sx={{ mt: 2 }}>
          Suggested Actions
        </Typography>
        {insight.suggested_actions.length > 0 ? (
          <List dense disablePadding>
            {insight.suggested_actions.map((action) => (
              <ListItem key={action} disablePadding sx={{ py: 0.25 }}>
                <ListItemText primary={`• ${action}`} />
              </ListItem>
            ))}
          </List>
        ) : (
          <Typography variant="body2" color="text.secondary">
            No actions suggested.
          </Typography>
        )}

        <Typography
          variant="caption"
          color="text.secondary"
          sx={{ display: 'block', mt: 3 }}
        >
          AI generated · {insight.provider}
        </Typography>
      </CardContent>
    </Card>
  );
}
