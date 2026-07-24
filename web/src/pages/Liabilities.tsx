import { useMemo } from 'react';
import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import { useSettings } from '../hooks/useSettings';
import { useLiabilityTypes } from '../hooks/useLiabilityTypes';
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

const LIABILITY_TYPE_TRANSLATIONS: Record<string, string> = {
  credit_card: 'creditCard',
  mortgage: 'mortgage',
  loan: 'loan',
};

export function Liabilities() {
  const { t } = useTranslation('liabilities');
  const { t: tCommon } = useTranslation('common');
  const { data: positionsData, isLoading: isLoadingPositions } = useQuery({
    queryKey: ['positions'],
    queryFn: () => api.positions.list() as any,
  });
  const { data: liabilityTypesConfig, isLoading: isLoadingTypes } = useLiabilityTypes();
  const { data: settings, isLoading: isLoadingSettings } = useSettings();
  const { data: ratesData, isLoading: isLoadingRates } = useLatestRates();
  const navigate = useNavigate();

  const storeDisplayCurrency = useDisplayCurrencyStore((s) => s.displayCurrency);
  const setDisplayCurrency = useDisplayCurrencyStore((s) => s.setDisplayCurrency);
  const displayCurrency =
    storeDisplayCurrency || settings?.base_currency || 'CNY';
  const currencies = settings?.supported_currencies ?? DEFAULT_CURRENCIES;
  const hasRates = !!ratesData?.rates && Object.keys(ratesData.rates).length > 0;

  const liabilityTypeStats = useMemo(() => {
    if (!positionsData || !liabilityTypesConfig) return [];

    const positions = positionsData.positions || [];
    const liabilityTypes = liabilityTypesConfig.liability_types;

    return Object.entries(liabilityTypes).map(([key, liabilityType]) => {
      let nativeTotal = 0;
      let convertedTotal = 0;
      let count = 0;

      positions.forEach((pos: any) => {
        if (pos.liability_type === key && pos.type === 'liability') {
          const value = pos.value;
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
        name: liabilityType.name,
        nativeTotal,
        convertedTotal,
        count,
      };
    });
  }, [positionsData, liabilityTypesConfig, ratesData, displayCurrency, hasRates]);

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
        {liabilityTypeStats.map((stat) => (
          <Card
            key={stat.key}
            className="cursor-pointer hover:shadow-md transition-shadow"
            onClick={() => navigate(`/liabilities/${stat.key}`)}
          >
            <CardContent className="pt-6">
              <div className="text-xl font-bold text-muted-foreground mb-2">
                { LIABILITY_TYPE_TRANSLATIONS[stat.key] ? tCommon(LIABILITY_TYPE_TRANSLATIONS[stat.key]) : stat.name }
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