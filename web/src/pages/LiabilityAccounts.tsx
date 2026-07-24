import { useTranslation } from 'react-i18next';
import { useMemo } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';
import { formatCurrency } from '../lib/currency';
import { useLiabilityTypes } from '../hooks/useLiabilityTypes';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Skeleton } from '../components/ui/skeleton';

const ACCOUNT_TYPE_STYLES: Record<string, string> = {
  current: 'bg-blue-100 text-blue-700',
  investment: 'bg-purple-100 text-purple-700',
  property: 'bg-amber-100 text-amber-700',
  savings: 'bg-green-100 text-green-700',
  mortgage: 'bg-red-100 text-red-700',
  credit_card: 'bg-orange-100 text-orange-700',
};

const LIABILITY_TYPE_TRANSLATIONS: Record<string, string> = {
  credit_card: 'creditCard',
  mortgage: 'mortgage',
  loan: 'loan',
};

const ACCOUNT_TYPE_ORDER: Record<string, number> = {
  credit_card: 0,
  current: 1,
  investment: 2,
  pension: 3,
  property: 4,
};

export function LiabilityAccounts() {
  const { t } = useTranslation(['accounts', 'common']);
  const { t: tCommon } = useTranslation('common');
  const { liabilityType } = useParams<{ liabilityType: string }>();
  const navigate = useNavigate();
  const { data: positionsData, isLoading: isLoadingPositions } = useQuery({
    queryKey: ['positions'],
    queryFn: () => api.positions.list() as any,
  });
  const { data: liabilityTypesConfig, isLoading: isLoadingTypes } = useLiabilityTypes();
  const { data: accountsData } = useQuery({
    queryKey: ['accounts'],
    queryFn: () => api.accounts.list() as any,
  });

  const liabilityTypeConfig = liabilityTypesConfig?.liability_types?.[liabilityType || ''];

  const accounts = useMemo(() => accountsData?.accounts || [], [accountsData]);

  const filteredPositions = useMemo(() => {
    if (!positionsData || !liabilityType) return [];
    return (positionsData.positions || []).filter(
      (p: any) => p.liability_type === liabilityType && p.type === 'liability'
    );
  }, [positionsData, liabilityType]);

  const groupedByAccount = useMemo(() => {
    const map = new Map<string, any[]>();
    filteredPositions.forEach((pos: any) => {
      const key = pos.account_id;
      if (!map.has(key)) map.set(key, []);
      map.get(key)!.push(pos);
    });
    return Array.from(map.entries())
      .map(([accountId, positions]) => {
        const account = accounts.find((a: any) => a.id === accountId);
        return {
          account: account || { id: accountId, name: t('common:unknownAccount'), account_type: t('common:unknownAccount') },
          positions,
        };
      })
      .sort((a, b) => {
        const orderA = ACCOUNT_TYPE_ORDER[a.account.account_type] ?? 99;
        const orderB = ACCOUNT_TYPE_ORDER[b.account.account_type] ?? 99;
        return orderA - orderB;
      });
  }, [filteredPositions, accounts]);

  if (isLoadingPositions || isLoadingTypes) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
          <Skeleton className="h-32" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => navigate('/liabilities')}>
          {t('common:back')}
        </Button>
        <div>
          <h1 className="text-2xl font-bold">
            {liabilityType && LIABILITY_TYPE_TRANSLATIONS[liabilityType] ? tCommon(LIABILITY_TYPE_TRANSLATIONS[liabilityType]) : (liabilityTypeConfig?.name || liabilityType)}
          </h1>
          <p className="text-sm text-muted-foreground">
            {filteredPositions.length} position{filteredPositions.length !== 1 ? 's' : ''}
          </p>
        </div>
      </div>

      <div className="flex flex-wrap gap-4">
        {groupedByAccount.length > 0 ? (
          groupedByAccount.map(({ account, positions }) => (
            <Card key={account.id} className="overflow-hidden">
              <CardHeader className="py-2 px-4">
                <CardTitle className="text-sm font-medium flex items-center gap-2">
                  <span className="text-muted-foreground">{t('common:account')}</span>
                  {account.name}
                  <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${ACCOUNT_TYPE_STYLES[account.account_type] || 'bg-gray-100 text-gray-700'}`}>
                    {account.account_type ? t(account.account_type) : account.account_type}
                  </span>
                </CardTitle>
              </CardHeader>
              <CardContent className="p-4 pt-0">
                <div className="flex flex-col gap-4">
                  {positions.map((pos: any) => (
                    <Card
                      key={pos.id}
                      className="w-64 cursor-pointer hover:shadow-md transition-shadow"
                      onClick={() => navigate(`/positions/${pos.id}`)}
                    >
                      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">{pos.name}</CardTitle>
                        <div className="flex items-center gap-1">
                          {pos.interest_rate != null && pos.interest_rate > 0 && (
                            <span className="text-xs px-1.5 py-0.5 rounded bg-blue-100 text-blue-700">
                              {pos.interest_rate}%
                            </span>
                          )}
                          <span className="text-xs px-2 py-1 rounded bg-red-100 text-red-700">{t('common:liability')}</span>
                        </div>
                      </CardHeader>
                      <CardContent>
                        <div className="text-2xl font-bold">
                          {formatCurrency(pos.value, pos.currency || 'USD')}
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                </div>
              </CardContent>
            </Card>
          ))
        ) : (
          <p className="text-center text-muted-foreground py-8">{t('noPositionsFound')}</p>
        )}
      </div>
    </div>
  );
}
