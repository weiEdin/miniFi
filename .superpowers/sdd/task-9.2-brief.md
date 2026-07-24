### Task 9.2: Create ManualEntry component

**Files:**
- Create: `web/src/components/import/ManualEntry.tsx`

**Interfaces:**
- Consumes: `api.assets.create()`
- Produces: ManualEntry component

- [ ] **Step 1: Create ManualEntry component**

```tsx
// web/src/components/import/ManualEntry.tsx
import { useState } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface ManualEntryProps {
  accountId: string;
  accountCurrency: string;
  onSubmit: (data: {
    asset_type: string;
    name: string;
    market_value: number;
    currency: string;
  }) => void;
}

export function ManualEntry({ accountId, accountCurrency, onSubmit }: ManualEntryProps) {
  const [assetType, setAssetType] = useState('cash');
  const [name, setName] = useState('');
  const [value, setValue] = useState('');
  const [currency, setCurrency] = useState(accountCurrency);

  const handleSubmit = () => {
    if (name && value) {
      onSubmit({
        asset_type: assetType,
        name,
        market_value: parseFloat(value),
        currency,
      });
      setName('');
      setValue('');
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>Manual Entry</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <Select value={assetType} onValueChange={setAssetType}>
          <SelectTrigger>
            <SelectValue placeholder="Asset Type" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="cash">Cash</SelectItem>
            <SelectItem value="stock">Stock</SelectItem>
            <SelectItem value="fund">Fund</SelectItem>
            <SelectItem value="bond">Bond</SelectItem>
            <SelectItem value="property">Property</SelectItem>
            <SelectItem value="other">Other</SelectItem>
          </SelectContent>
        </Select>
        
        <Input
          placeholder="Asset Name"
          value={name}
          onChange={(e) => setName(e.target.value)}
        />
        
        <Input
          type="number"
          placeholder="Value"
          value={value}
          onChange={(e) => setValue(e.target.value)}
        />
        
        <Select value={currency} onValueChange={setCurrency}>
          <SelectTrigger>
            <SelectValue placeholder="Currency" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="GBP">GBP</SelectItem>
            <SelectItem value="USD">USD</SelectItem>
            <SelectItem value="CNY">CNY</SelectItem>
          </SelectContent>
        </Select>
        
        <Button onClick={handleSubmit} className="w-full">Save Entry</Button>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 2: Commit**

```bash
git add web/src/components/import/
git commit -m "feat: create ManualEntry component"
```

