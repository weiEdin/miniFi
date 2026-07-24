### Task 7.1: Create AccountCard component

**Files:**
- Create: `web/src/components/assets/AccountCard.tsx`
- Create: `web/src/components/assets/AccountList.tsx`

**Interfaces:**
- Consumes: Account data
- Produces: AccountCard, AccountList components

- [ ] **Step 1: Create AccountCard component**

```tsx
// web/src/components/assets/AccountCard.tsx
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';
import { Button } from '../ui/button';

interface AccountCardProps {
  account: {
    id: string;
    name: string;
    currency: string;
    assets: Array<{
      market_value: number;
    }>;
  };
  onViewDetails: (id: string) => void;
}

export function AccountCard({ account, onViewDetails }: AccountCardProps) {
  const totalValue = account.assets?.reduce((sum, asset) => sum + asset.market_value, 0) || 0;

  return (
    <Card className="hover:shadow-md transition-shadow cursor-pointer">
      <CardHeader className="pb-2">
        <div className="flex items-center justify-between">
          <CardTitle className="text-lg">{account.name}</CardTitle>
          <Badge variant="outline">{account.currency}</Badge>
        </div>
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold mb-4">
          {new Intl.NumberFormat('en-US', {
            style: 'currency',
            currency: account.currency,
            minimumFractionDigits: 0,
          }).format(totalValue)}
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={() => onViewDetails(account.id)}>
            View Details
          </Button>
          <Button variant="outline" size="sm">
            Import
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 2: Create AccountList component**

```tsx
// web/src/components/assets/AccountList.tsx
import { AccountCard } from './AccountCard';

interface AccountListProps {
  accounts: Array<{
    id: string;
    name: string;
    currency: string;
    assets: Array<{
      market_value: number;
    }>;
  }>;
  onViewDetails: (id: string) => void;
}

export function AccountList({ accounts, onViewDetails }: AccountListProps) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
      {accounts.map((account) => (
        <AccountCard
          key={account.id}
          account={account}
          onViewDetails={onViewDetails}
        />
      ))}
    </div>
  );
}
```

- [ ] **Step 3: Commit**

```bash
git add web/src/components/assets/
git commit -m "feat: create AccountCard and AccountList components"
```

