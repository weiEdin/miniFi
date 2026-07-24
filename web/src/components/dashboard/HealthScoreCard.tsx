import { useTranslation } from 'react-i18next';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface HealthScoreCardProps {
  score: number;
  status: string;
}

const statusColors: Record<string, string> = {
  green: '#22C55E',
  yellow: '#F59E0B',
  red: '#EF4444',
};

export function HealthScoreCard({ score, status }: HealthScoreCardProps) {
  const { t } = useTranslation('dashboard');
  const color = statusColors[status] || '#64748B';
  const circumference = 2 * Math.PI * 45;
  const offset = circumference - (score / 100) * circumference;

  return (
    <Card>
      <CardHeader>
          <CardTitle className="text-sm font-medium text-muted-foreground">
            {t('healthScore')}
          </CardTitle>
      </CardHeader>
      <CardContent className="flex items-center justify-center">
        <div className="relative">
          <svg width="120" height="120" viewBox="0 0 120 120">
            <circle
              cx="60"
              cy="60"
              r="45"
              fill="none"
              stroke="#E2E8F0"
              strokeWidth="8"
            />
            <circle
              cx="60"
              cy="60"
              r="45"
              fill="none"
              stroke={color}
              strokeWidth="8"
              strokeLinecap="round"
              strokeDasharray={circumference}
              strokeDashoffset={offset}
              transform="rotate(-90 60 60)"
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <span className="text-2xl font-bold">{Math.round(score)}</span>
            <span className="text-xs text-muted-foreground capitalize">{status}</span>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
