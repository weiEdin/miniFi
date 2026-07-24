import { useTranslation } from 'react-i18next';
import { PieChart, Pie, Cell, ResponsiveContainer, Legend, Tooltip } from 'recharts';

interface PieChartContentProps {
  data: Array<{
    name: string;
    value: number;
  }>;
  colors?: string[];
  height?: number;
  currency?: string;
}

const DEFAULT_COLORS = [
  '#6366F1', '#22C55E', '#F59E0B', '#EF4444', '#8B5CF6',
  '#EC4899', '#06B6D4', '#14B8A6', '#A855F7', '#F97316',
];

function formatValue(value: number, name: string) {
  // Custom currency symbols
  const currencySymbols: Record<string, string> = {
    'CNY': '¥',
    'USD': '$',
    'GBP': '£',
    'EUR': '€',
    'JPY': '¥',
    'HKD': 'HK$',
  };
  
  if (currencySymbols[name]) {
    const symbol = currencySymbols[name];
    const formatted = value.toLocaleString('en-US', {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    });
    return `${name} ${symbol}${formatted}`;
  }
  return value.toFixed(2);
}

export function PieChartContent({ data, colors = DEFAULT_COLORS, height = 280 }: PieChartContentProps) {
  const { t } = useTranslation('dashboard');
  const total = data.reduce((sum, item) => sum + item.value, 0);

  const chartData = data.map((item) => ({
    name: item.name,
    value: item.value,
    percent: total > 0 ? ((item.value / total) * 100).toFixed(1) : '0',
  }));

  const renderLegend = (props: any) => {
    const { payload } = props;
    return (
      <div className="flex flex-wrap justify-center gap-2 mt-2">
        {payload?.map((entry: any, index: number) => (
          <div key={index} className="flex items-center gap-1 text-sm">
            <span className="w-3 h-3 rounded-full" style={{ backgroundColor: entry.color }} />
            <span>{entry.value}</span>
            <span className="text-muted-foreground">({chartData.find(d => d.name === entry.value)?.percent}%)</span>
          </div>
        ))}
      </div>
    );
  };

  const CustomTooltip = ({ active, payload }: any) => {
    if (active && payload && payload.length) {
      const data = payload[0];
      return (
        <div className="bg-white border rounded p-2 shadow-sm">
          <p className="font-medium">{data.name}</p>
          <p className="text-sm">{formatValue(data.value, data.name)}</p>
        </div>
      );
    }
    return null;
  };

  if (total === 0 || chartData.length === 0) {
    return <p className="text-center text-muted-foreground py-8">{t('noData')}</p>;
  }

  return (
    <ResponsiveContainer width="100%" height={height}>
      <PieChart>
        <Pie
          data={chartData}
          cx="50%"
          cy="50%"
          labelLine={false}
          outerRadius={80}
          fill="#8884d8"
          dataKey="value"
        >
          {chartData.map((_, index) => (
            <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
          ))}
        </Pie>
        <Tooltip content={<CustomTooltip />} />
        <Legend content={renderLegend} />
      </PieChart>
    </ResponsiveContainer>
  );
}