### Task 7.4: Create AddAccountWizard component

**Files:**
- Create: `web/src/components/assets/AddAccountWizard.tsx`
- Create: `web/src/pages/AddAccount.tsx`

**Interfaces:**
- Consumes: `api.accounts.create()`
- Produces: AddAccount page with wizard

- [ ] **Step 1: Create AddAccountWizard component**

```tsx
// web/src/components/assets/AddAccountWizard.tsx
import { useState } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

interface WizardData {
  account_type: string;
  name: string;
  institution: string;
  country: string;
  currency: string;
  domain: string;
  role: string;
}

interface AddAccountWizardProps {
  onComplete: (data: WizardData) => void;
}

const steps = ['Type', 'Info', 'Rules', 'Import', 'Assets'];

export function AddAccountWizard({ onComplete }: AddAccountWizardProps) {
  const [step, setStep] = useState(0);
  const [data, setData] = useState<WizardData>({
    account_type: 'current',
    name: '',
    institution: '',
    country: 'UK',
    currency: 'GBP',
    domain: 'UK_OPERATIONS',
    role: 'PAYMENT_HUB',
  });

  const handleNext = () => {
    if (step < steps.length - 1) {
      setStep(step + 1);
    } else {
      onComplete(data);
    }
  };

  const handleBack = () => {
    if (step > 0) {
      setStep(step - 1);
    }
  };

  return (
    <Card className="max-w-2xl mx-auto">
      <CardHeader>
        <CardTitle>Create Account - Step {step + 1}: {steps[step]}</CardTitle>
      </CardHeader>
      <CardContent>
        {step === 0 && (
          <div className="grid grid-cols-3 gap-4">
            {['current', 'savings', 'investment', 'property', 'credit_card', 'other'].map((type) => (
              <Button
                key={type}
                variant={data.account_type === type ? 'default' : 'outline'}
                onClick={() => setData({ ...data, account_type: type })}
              >
                {type}
              </Button>
            ))}
          </div>
        )}

        {step === 1 && (
          <div className="space-y-4">
            <Input
              placeholder="Account Name"
              value={data.name}
              onChange={(e) => setData({ ...data, name: e.target.value })}
            />
            <Input
              placeholder="Institution"
              value={data.institution}
              onChange={(e) => setData({ ...data, institution: e.target.value })}
            />
            <Select value={data.country} onValueChange={(v) => setData({ ...data, country: v })}>
              <SelectTrigger>
                <SelectValue placeholder="Country" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="UK">UK</SelectItem>
                <SelectItem value="US">US</SelectItem>
                <SelectItem value="CN">China</SelectItem>
              </SelectContent>
            </Select>
            <Select value={data.currency} onValueChange={(v) => setData({ ...data, currency: v })}>
              <SelectTrigger>
                <SelectValue placeholder="Currency" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="GBP">GBP</SelectItem>
                <SelectItem value="USD">USD</SelectItem>
                <SelectItem value="CNY">CNY</SelectItem>
              </SelectContent>
            </Select>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-4">
            <p className="text-muted-foreground">Configure alert rules for this account</p>
            {/* Rule configuration will be added in Phase 8 */}
          </div>
        )}

        {step === 3 && (
          <div className="space-y-4">
            <p className="text-muted-foreground">Configure import settings</p>
            {/* Import configuration will be added in Phase 9 */}
          </div>
        )}

        {step === 4 && (
          <div className="space-y-4">
            <p className="text-muted-foreground">Add initial assets</p>
            {/* Asset addition will be added later */}
          </div>
        )}

        <div className="flex justify-between mt-6">
          <Button variant="outline" onClick={handleBack} disabled={step === 0}>
            Back
          </Button>
          <Button onClick={handleNext}>
            {step === steps.length - 1 ? 'Create Account' : 'Next'}
          </Button>
        </div>
      </CardContent>
    </Card>
  );
}
```

- [ ] **Step 2: Create AddAccount page**

```tsx
// web/src/pages/AddAccount.tsx
import { useNavigate } from 'react-router-dom';
import { AddAccountWizard } from '../components/assets/AddAccountWizard';
import { api } from '../lib/api';
import { useMutation, useQueryClient } from '@tanstack/react-query';

export function AddAccount() {
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const mutation = useMutation({
    mutationFn: (data: any) => api.accounts.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['accounts'] });
      navigate('/assets');
    },
  });

  return (
    <div className="py-8">
      <AddAccountWizard onComplete={(data) => mutation.mutate(data)} />
    </div>
  );
}
```

- [ ] **Step 3: Update App.tsx with route**

```tsx
// web/src/App.tsx - add route
import { AddAccount } from './pages/AddAccount';

// In Routes:
<Route path="/accounts/new" element={<AddAccount />} />
```

- [ ] **Step 4: Commit**

```bash
git add web/src/
git commit -m "feat: create AddAccountWizard and AddAccount page"
```

---

## Phase 8: Rule Management Page

