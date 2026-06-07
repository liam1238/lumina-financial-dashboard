import { Card, CardContent, Typography } from '@mui/material';

interface StatCardProps {
  label: string;
  value: string | number;
  color?: 'success.main' | 'error.main' | 'warning.main' | 'info.main' | 'text.primary';
}

export default function StatCard({ label, value, color = 'text.primary' }: StatCardProps) {
  return (
    <Card sx={{ height: '100%' }}>
      <CardContent>
        <Typography variant="body2" color="text.secondary" gutterBottom>
          {label}
        </Typography>
        <Typography variant="h4" color={color} fontWeight={600}>
          {value}
        </Typography>
      </CardContent>
    </Card>
  );
}
