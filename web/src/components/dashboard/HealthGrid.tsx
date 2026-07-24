import { useTranslation } from 'react-i18next';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import type { HealthDimension } from '../../hooks/useHealth';

interface HealthGridProps {
  dimensions: HealthDimension[];
}

const statusColors: Record<string, string> = {
  green: 'bg-green-500',
  yellow: 'bg-yellow-500',
  red: 'bg-red-500',
};

const dimensionKeys: Record<string, string> = {
  liquidity: 'liquidity',
  cashflow: 'cashflow',
  debt: 'debt',
  concentration: 'concentration',
  staleness: 'freshness',
  action: 'action',
};

export function HealthGrid({ dimensions }: HealthGridProps) {
  const { t } = useTranslation('dashboard');
  return (
    <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
      {dimensions.map((dim) => (
        <Card key={dim.dimension}>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium">
              {dimensionKeys[dim.dimension] ? t(dimensionKeys[dim.dimension]) : dim.dimension}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <div className="text-2xl font-bold">{dim.score}</div>
              <div className={`w-3 h-3 rounded-full ${statusColors[dim.status]}`} />
            </div>
            <p className="text-xs text-muted-foreground mt-2">{dim.message}</p>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
