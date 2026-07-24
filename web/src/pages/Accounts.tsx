import { useMemo, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useTranslation } from 'react-i18next';
import { useAssets } from '../hooks/useAssets';
import { AccountTypeTabs } from '../components/accounts/AccountTypeTabs';
import { AccountCardGrid } from '../components/accounts/AccountCardGrid';
import { Button } from '../components/ui/button';
import { Skeleton } from '../components/ui/skeleton';

export function Accounts() {
  const { t } = useTranslation(['accounts', 'common']);
  const { data: accountsData, isLoading } = useAssets();
  const [activeType, setActiveType] = useState('all');
  const [showInactive, setShowInactive] = useState(false);
  const navigate = useNavigate();

  const accounts = useMemo(
    () => accountsData?.accounts || [],
    [accountsData],
  );

  const activeAccounts = useMemo(() => {
    return accounts
      .filter(account => account.is_active)
      .filter(account => activeType === 'all' || account.account_type === activeType);
  }, [accounts, activeType]);

  const inactiveAccounts = useMemo(() => {
    return accounts
      .filter(account => !account.is_active)
      .filter(account => activeType === 'all' || account.account_type === activeType);
  }, [accounts, activeType]);

  const typeCounts = useMemo(() => {
    const counts: Record<string, number> = { all: 0 };
    accounts.forEach(account => {
      if (account.is_active) {
        counts.all = (counts.all || 0) + 1;
        counts[account.account_type] = (counts[account.account_type] || 0) + 1;
      }
    });
    return counts;
  }, [accounts]);

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-48" />
        <Skeleton className="h-12" />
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
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">{t('title')}</h1>
        <div className="flex items-center gap-4">
          <label className="flex items-center gap-2 text-sm">
            <input
              type="checkbox"
              checked={showInactive}
              onChange={(e) => setShowInactive(e.target.checked)}
              className="rounded"
            />
            {t('showInactive')}
          </label>
          <Button onClick={() => navigate('/accounts/new')}>{t('addAccount')}</Button>
        </div>
      </div>

      <AccountTypeTabs
        activeType={activeType}
        onTypeChange={setActiveType}
        typeCounts={typeCounts}
      />

      <div className="space-y-6">
        <div>
          <h2 className="text-sm font-medium text-muted-foreground mb-3">{t('common:active')}</h2>
          <AccountCardGrid accounts={activeAccounts} />
        </div>
        {showInactive && (
          <div className="pt-6 border-t">
            <h2 className="text-sm font-medium text-muted-foreground mb-3">{t('common:inactive')}</h2>
            <AccountCardGrid accounts={inactiveAccounts} />
          </div>
        )}
      </div>
    </div>
  );
}