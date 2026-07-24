import { useMemo } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import { useSettings } from '../hooks/useSettings';
import { useAssetTypes } from '../hooks/useAssetTypes';
import { useLatestRates } from '../hooks/useDashboard';
import {
  useDisplayCurrencyStore,
  formatCurrency,
  getConversionRate,
  DEFAULT_CURRENCIES,
} from '../lib/currency';
import { Card, CardContent } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';
import { CurrencySelect } from '../components/ui/currency-select';

const ASSET_TYPE_TRANSLATIONS: Record<string, string> = {
  cash: 'cash',
  equity: 'equity',
  fixed_income: 'fixedIncome',
  real_estate: 'realEstate',
  pension: 'pension',
  commodity: 'commodity',
  alternative: 'alternative',
};

export function Assets() {
  const { t } = useTranslation('assets');
  const { t: tCommon } = useTranslation('common');
  const { data: positionsData, isLoading: isLoadingPositions } = useQuery({
    queryKey: ['positions'],
    queryFn: () => api.positions.list() as any,
  });
  const { data: assetTypesConfig, isLoading: isLoadingTypes } = useAssetTypes();
  const { data: settings, isLoading: isLoadingSettings } = useSettings();
  const { data: ratesData, isLoading: isLoadingRates } = useLatestRates();
  const navigate = useNavigate();

  const storeDisplayCurrency = useDisplayCurrencyStore((s) => s.displayCurrency);
  const setDisplayCurrency = useDisplayCurrencyStore((s) => s.setDisplayCurrency);
  const displayCurrency =
    storeDisplayCurrency || settings?.base_currency || 'CNY';
  const currencies = settings?.supported_currencies ?? DEFAULT_CURRENCIES;
  const hasRates = !!ratesData?.rates && Object.keys(ratesData.rates).length > 0;

  const assetTypeStats = useMemo(() => {
    if (!positionsData || !assetTypesConfig) return [];

    const positions = positionsData.positions || [];
    const assetTypes = assetTypesConfig.asset_types;

    return Object.entries(assetTypes).map(([key, assetType]) => {
      let nativeTotal = 0;
      let convertedTotal = 0;
      let count = 0;

      positions.forEach((pos: any) => {
        if (pos.asset_type === key && pos.type === 'asset') {
          const sign = assetType.negative ? -1 : 1;
          const value = pos.value * sign;
          nativeTotal += value;
          count += 1;

          const posCurrency = pos.currency || displayCurrency;
          const rate = hasRates
            ? getConversionRate(ratesData?.rates, posCurrency, displayCurrency)
            : 1;
          convertedTotal += value * rate;
        }
      });

      return {
        key,
        name: assetType.name,
        nativeTotal,
        convertedTotal,
        count,
        negative: assetType.negative,
      };
    });
  }, [positionsData, assetTypesConfig, ratesData, displayCurrency, hasRates]);

  if (isLoadingPositions || isLoadingTypes || isLoadingSettings || isLoadingRates) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <Skeleton className="h-40" />
          <Skeleton className="h-40" />
          <Skeleton className="h-40" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">{t('title')}</h1>
        <CurrencySelect value={displayCurrency} onValueChange={setDisplayCurrency} currencies={currencies} className="w-32" />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {assetTypeStats.map((stat) => (
          <Card
            key={stat.key}
            className="cursor-pointer hover:shadow-md transition-shadow"
            onClick={() => navigate(`/assets/${stat.key}`)}
          >
            <CardContent className="pt-6">
              <div className="text-xl font-bold text-muted-foreground mb-2">
                {ASSET_TYPE_TRANSLATIONS[stat.key] ? tCommon(ASSET_TYPE_TRANSLATIONS[stat.key]) : stat.name}
              </div>
              <div className="text-3xl font-bold">
                {formatCurrency(stat.convertedTotal, displayCurrency)}
              </div>
              {hasRates && stat.convertedTotal !== stat.nativeTotal && (
                <p className="text-xs text-muted-foreground mt-1">
                  {t('nativeSum')} {stat.nativeTotal.toLocaleString('en-US', {
                    minimumFractionDigits: 2,
                    maximumFractionDigits: 2,
                  })}
                </p>
              )}
              <p className="text-xs text-muted-foreground mt-1">
                {stat.count} {stat.count !== 1 ? tCommon('positions') : tCommon('position')}
              </p>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}