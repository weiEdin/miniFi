import { useTranslation } from 'react-i18next';
import { useNavigate } from 'react-router-dom';
import { formatCurrency } from '../../lib/currency';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface Account {
  id: string;
  name: string;
  account_type: string;
  currency: string;
  is_active: boolean;
  balance: number;
}

interface AccountCardGridProps {
  accounts: Account[];
}

const TYPE_COLORS: Record<string, string> = {
  current: 'bg-blue-100 text-blue-700',
  savings: 'bg-emerald-100 text-emerald-700',
  investment: 'bg-purple-100 text-purple-700',
  pension: 'bg-indigo-100 text-indigo-700',
  mortgage: 'bg-red-100 text-red-700',
  credit_card: 'bg-orange-100 text-orange-700',
  property: 'bg-amber-100 text-amber-700',
  insurance: 'bg-teal-100 text-teal-700',
  commodity: 'bg-cyan-100 text-cyan-700',
};

function typeColor(type: string): string {
  return TYPE_COLORS[type] || 'bg-muted text-muted-foreground';
}

export function AccountCardGrid({ accounts }: AccountCardGridProps) {
  const { t } = useTranslation(['accounts', 'common']);
  const navigate = useNavigate();

  if (accounts.length === 0) {
    return (
      <div className="text-center py-8 text-muted-foreground">
        {t('noAccountsFound')}
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {accounts.map((account) => (
        <Card
          key={account.id}
          className="cursor-pointer hover:shadow-md transition-shadow"
          onClick={() => navigate(`/accounts/${account.id}`)}
        >
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium">{account.name}</CardTitle>
            <span className={`text-xs px-2 py-1 rounded font-medium ${typeColor(account.account_type)}`}>
              {account.account_type ? t(account.account_type) : account.account_type}
            </span>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${
                account.is_active
                  ? 'bg-green-100 text-green-700'
                  : 'bg-zinc-100 text-zinc-600'
              }`}>
                {account.is_active ? t('common:active') : t('common:inactive')}
              </span>
              <span className="text-lg font-bold">
                {formatCurrency(account.balance, account.currency)}
              </span>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}