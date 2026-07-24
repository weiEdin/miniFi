import { useTranslation } from 'react-i18next';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface AssetPieChartProps {
  assets: Array<{
    name: string;
    market_value: number;
  }>;
}

const COLORS = ['#6366F1', '#22C55E', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899'];

const ASSET_TYPE_TRANSLATIONS: Record<string, string> = {
  cash: 'cash',
  equity: 'equity',
  fixed_income: 'fixedIncome',
  real_estate: 'realEstate',
  pension: 'pension',
  commodity: 'commodity',
  alternative: 'alternative',
};

export function AssetPieChart({ assets }: AssetPieChartProps) {
  const { t } = useTranslation(['dashboard', 'common']);
  const total = assets.reduce((sum, asset) => sum + asset.market_value, 0);

  const data = assets.map((asset) => ({
    name: ASSET_TYPE_TRANSLATIONS[asset.name] ? t(`common:${ASSET_TYPE_TRANSLATIONS[asset.name]}`) : asset.name,
    value: asset.market_value,
    percent: total > 0 ? ((asset.market_value / total) * 100).toFixed(1) : '0',
  }));

  const renderLegend = (props: any) => {
    const { payload } = props;
    return (
      <div className="flex flex-wrap justify-center gap-2 mt-2">
        {payload?.map((entry: any, index: number) => (
          <div key={index} className="flex items-center gap-1 text-sm">
            <span className="w-3 h-3 rounded-full" style={{ backgroundColor: entry.color }} />
            <span>{entry.value}</span>
            <span className="text-muted-foreground">({data.find(d => d.name === entry.value)?.percent}%)</span>
          </div>
        ))}
      </div>
    );
  };

  return (
    <Card>
      <CardHeader>
          <CardTitle className="text-sm font-medium text-muted-foreground">
            {t('assetDistribution')}
          </CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={300}>
          <PieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              labelLine={false}
              outerRadius={80}
              fill="#8884d8"
              dataKey="value"
            >
              {data.map((_, index) => (
                <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend content={renderLegend} />
          </PieChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
