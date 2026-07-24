import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useDashboard, useLatestRates } from '../hooks/useDashboard';
import { useSettings } from '../hooks/useSettings';
import { useHealth } from '../hooks/useHealth';
import { usePositions } from '../hooks/usePositions';
import { HealthScoreCard } from '../components/dashboard/HealthScoreCard';
import { HealthGrid } from '../components/dashboard/HealthGrid';
import { PieChartContent } from '../components/dashboard/PieChartContent';
import { ActionItems } from '../components/dashboard/ActionItems';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '../components/ui/tabs';
import { CurrencySelect } from '../components/ui/currency-select';
import { useNavigate } from 'react-router-dom';
import {
  useDisplayCurrencyStore,
  formatCurrency,
  getConversionRate,
  DEFAULT_CURRENCIES,
} from '../lib/currency';

export function Dashboard() {
  const { t } = useTranslation('dashboard');
  const { data, isLoading, error } = useDashboard();
  const { data: settings } = useSettings();
  const { data: healthData } = useHealth();
  const { data: positionsData } = usePositions();
  const { data: ratesData } = useLatestRates();
  const navigate = useNavigate();
  const [assetTab, setAssetTab] = useState('by-type');
  const [liabilityTab, setLiabilityTab] = useState('by-type');

  const storeDisplayCurrency = useDisplayCurrencyStore((s) => s.displayCurrency);
  const setDisplayCurrency = useDisplayCurrencyStore((s) => s.setDisplayCurrency);
  const displayCurrency = storeDisplayCurrency || settings?.base_currency || data?.net_worth_currency || 'CNY';
  const currencies = settings?.supported_currencies ?? DEFAULT_CURRENCIES;

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-32" />
        <Skeleton className="h-32" />
      </div>
    );
  }

  if (error || !data) {
    return <div className="text-red-500">{t('errorLoading')}</div>;
  }

  const baseCurrency = data.net_worth_currency || 'CNY';
  const rate = getConversionRate(ratesData?.rates, baseCurrency, displayCurrency);
  const hasRates = !!ratesData?.rates && Object.keys(ratesData.rates).length > 0;

  const convertedNetWorth = !hasRates || baseCurrency === displayCurrency
    ? data.net_worth
    : data.net_worth * rate;
  const convertedTotalAssets = !hasRates || baseCurrency === displayCurrency
    ? data.total_assets
    : data.total_assets * rate;
  const convertedTotalLiabilities = !hasRates || baseCurrency === displayCurrency
    ? data.total_liabilities
    : data.total_liabilities * rate;

  const actionItems = healthData?.dimensions
    ?.filter(d => d.status === 'red')
    .map((d, i) => ({
      id: `action-${i}`,
      title: `${d.dimension} ${t('needsAttention')}`,
      description: d.message,
      priority: 'high' as const,
      type: d.dimension,
    })) || [];

  const currency = displayCurrency;

  const positions = positionsData?.positions || [];

  const assetGrouping: Record<string, number> = {};
  const liabilityGrouping: Record<string, number> = {};
  positions.forEach((pos) => {
    const v = pos.value;
    if (pos.type === 'asset' && v > 0) {
      const key = pos.asset_type || 'other';
      const posCurrency = pos.currency || displayCurrency;
      const posRate = hasRates
        ? getConversionRate(ratesData?.rates, posCurrency, displayCurrency)
        : 1;
      assetGrouping[key] = (assetGrouping[key] || 0) + v * posRate;
    } else if (pos.type === 'liability' && v < 0) {
      const key = pos.liability_type || 'other';
      const posCurrency = pos.currency || displayCurrency;
      const posRate = hasRates
        ? getConversionRate(ratesData?.rates, posCurrency, displayCurrency)
        : 1;
      liabilityGrouping[key] = (liabilityGrouping[key] || 0) + Math.abs(v) * posRate;
    }
  });

  const assetChartData = Object.entries(assetGrouping)
    .map(([name, value]) => ({ name, value }))
    .sort((a, b) => b.value - a.value);

  const liabilityChartData = Object.entries(liabilityGrouping)
    .map(([name, value]) => ({ name, value }))
    .sort((a, b) => b.value - a.value);

  // Currency breakdown data - use original values for pie chart
  const assetsByCurrency = data.assets_by_currency || {};
  const liabilitiesByCurrency = data.liabilities_by_currency || {};

  const assetCurrencyData = Object.entries(assetsByCurrency)
    .map(([name, data]) => ({ name, value: data.original }))
    .sort((a, b) => b.value - a.value);

  const liabilityCurrencyData = Object.entries(liabilitiesByCurrency)
    .map(([name, data]) => ({ name, value: data.original }))
    .sort((a, b) => b.value - a.value);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">{t('title')}</h1>
        <CurrencySelect value={displayCurrency} onValueChange={setDisplayCurrency} currencies={currencies} className="w-32" />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">
              {t('netWorth')}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold mb-4">
              {formatCurrency(convertedNetWorth, currency)}
            </div>
            <PieChartContent data={[
              { name: t('assetsLabel'), value: convertedTotalAssets },
              { name: t('liabilitiesLabel'), value: convertedTotalLiabilities },
            ]} colors={['#22C55E', '#EF4444']} height={320} />
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">
              {t('totalAssetValue')}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-emerald-600 mb-4">
              {formatCurrency(convertedTotalAssets, currency)}
            </div>
            <Tabs value={assetTab} onValueChange={setAssetTab}>
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="by-type">{t('byType')}</TabsTrigger>
                <TabsTrigger value="by-currency">{t('byCurrency')}</TabsTrigger>
              </TabsList>
              <TabsContent value="by-type">
                <PieChartContent data={assetChartData} height={260} />
              </TabsContent>
              <TabsContent value="by-currency">
                <PieChartContent data={assetCurrencyData} height={260} />
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">
              {t('totalLiability')}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-red-600 mb-4">
              {formatCurrency(-convertedTotalLiabilities, currency)}
            </div>
            <Tabs value={liabilityTab} onValueChange={setLiabilityTab}>
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="by-type">{t('byType')}</TabsTrigger>
                <TabsTrigger value="by-currency">{t('byCurrency')}</TabsTrigger>
              </TabsList>
              <TabsContent value="by-type">
                <PieChartContent data={liabilityChartData} colors={['#EF4444', '#F97316', '#A855F7', '#EC4899', '#F59E0B', '#6366F1', '#06B6D4', '#14B8A6', '#8B5CF6']} height={260} />
              </TabsContent>
              <TabsContent value="by-currency">
                <PieChartContent data={liabilityCurrencyData} colors={['#EF4444', '#F97316', '#A855F7', '#EC4899', '#F59E0B', '#6366F1', '#06B6D4', '#14B8A6', '#8B5CF6']} height={260} />
              </TabsContent>
            </Tabs>
          </CardContent>
        </Card>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <HealthScoreCard
          score={data.health_score}
          status={data.health_status}
        />

        <Card
          className="cursor-pointer hover:bg-zinc-50 dark:hover:bg-zinc-800 transition-colors"
          onClick={() => navigate('/accounts')}
        >
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">
              {t('accounts')}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-4xl font-bold">{data.account_count}</div>
            <div className="text-sm text-muted-foreground mt-1">{t('clickToManage')}</div>
          </CardContent>
        </Card>

        <Card
          className="cursor-pointer hover:bg-zinc-50 dark:hover:bg-zinc-800 transition-colors"
          onClick={() => navigate('/assets')}
        >
          <CardHeader>
            <CardTitle className="text-sm font-medium text-muted-foreground">
              {t('assetsLabel')}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-4xl font-bold">{data.asset_count}</div>
            <div className="text-sm text-muted-foreground mt-1">{t('clickToManage')}</div>
          </CardContent>
        </Card>

        <ActionItems items={actionItems} />
      </div>

      {healthData?.dimensions && (
        <HealthGrid dimensions={healthData.dimensions} />
      )}
    </div>
  );
}