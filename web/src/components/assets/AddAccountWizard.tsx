import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Label } from '../ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { CountryCombobox } from '../ui/country-combobox';
import { useSettings } from '../../hooks/useSettings';
import { DEFAULT_CURRENCIES } from '../../lib/currency';

interface WizardData {
  account_type: string;
  name: string;
  institution: string;
  country: string;
  currency: string;
  detail: string;
  account_number: string;
  sort_code: string;
}

interface PositionData {
  name: string;
  type: string;
  asset_type: string | null;
  liability_type: string | null;
  value: number;
  currency: string;
  interest_rate: number | null;
}

interface AddAccountWizardProps {
  onComplete: (accountData: WizardData, positionData: PositionData | null) => void;
  onCancel: () => void;
}

export function AddAccountWizard({ onComplete, onCancel }: AddAccountWizardProps) {
  const { t } = useTranslation(['accounts', 'common']);
  const { data: settings } = useSettings();
  const currencies = settings?.supported_currencies ?? DEFAULT_CURRENCIES;
  const [step, setStep] = useState(0);
  const [accountData, setAccountData] = useState<WizardData>({
    account_type: 'current',
    name: '',
    institution: '',
    country: '',
    currency: 'GBP',
    detail: '',
    account_number: '',
    sort_code: '',
  });
  const [positionData, setPositionData] = useState<PositionData>({
    name: '',
    type: 'asset',
    asset_type: 'cash',
    liability_type: null,
    value: 0,
    currency: 'GBP',
    interest_rate: null,
  });

  const accountTypes = [
    { value: 'current', label: t('current') },
    { value: 'savings', label: t('savings') },
    { value: 'investment', label: t('investment') },
    { value: 'pension', label: t('pension') },
    { value: 'property', label: t('property') },
    { value: 'insurance', label: t('insurance') },
    { value: 'commodity', label: t('commodity') },
  ];

  const assetTypes = [
    { value: 'cash', label: t('common:cash') },
    { value: 'equity', label: t('common:equity') },
    { value: 'fixed_income', label: t('common:fixedIncome') },
    { value: 'real_estate', label: t('common:realEstate') },
    { value: 'pension', label: t('common:pension') },
    { value: 'commodity', label: t('common:commodity') },
    { value: 'alternative', label: t('common:alternative') },
  ];

  const handleNext = () => {
    if (step === 0) {
      setStep(1);
    } else if (step === 1) {
      if (!accountData.name.trim() || !accountData.institution.trim()) return;
      setStep(2);
    } else {
      onComplete(accountData, positionData.name.trim() ? positionData : null);
      setPositionData({ name: '', type: 'asset', asset_type: 'cash', liability_type: null, value: 0, currency: 'GBP', interest_rate: null });
      setStep(0);
    }
  };

  const handleBack = () => {
    if (step > 0) setStep(step - 1);
  };

  return (
    <Card className="max-w-2xl mx-auto">
      <CardHeader>
        <CardTitle>{t('createAccount')}</CardTitle>
      </CardHeader>
      <CardContent>
        {step === 0 && (
          <div className="space-y-6">
            <div className="space-y-2">
              <Label className="text-sm font-medium">{t('common:accountType')}</Label>
              <div className="grid grid-cols-2 gap-2">
                {accountTypes.map((type) => (
                  <Button
                    key={type.value}
                    variant={accountData.account_type === type.value ? 'default' : 'outline'}
                    className="justify-start"
                    onClick={() => setAccountData({ ...accountData, account_type: type.value })}
                  >
                    {type.label}
                  </Button>
                ))}
              </div>
            </div>
          </div>
        )}

        {step === 1 && (
          <div className="space-y-6">
            <div className="space-y-2">
              <Label htmlFor="name">{t('accountName')}</Label>
              <Input
                id="name"
                placeholder={t('accountNamePlaceholder')}
                value={accountData.name}
                onChange={(e) => setAccountData({ ...accountData, name: e.target.value })}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="institution">{t('common:institution')}</Label>
              <Input
                id="institution"
                placeholder={t('institutionPlaceholder')}
                value={accountData.institution}
                onChange={(e) => setAccountData({ ...accountData, institution: e.target.value })}
              />
            </div>
            <div className="space-y-2">
              <Label>{t('common:country')}</Label>
              <CountryCombobox
                value={accountData.country}
                onValueChange={(v) => setAccountData({ ...accountData, country: v })}
              />
            </div>
            <div className="space-y-2">
              <Label>{t('common:currency')}</Label>
              <div className="flex flex-wrap gap-2">
                {currencies.map((currency) => (
                  <Button
                    key={currency}
                    variant={accountData.currency === currency ? 'default' : 'outline'}
                    size="sm"
                    onClick={() => setAccountData({ ...accountData, currency })}
                  >
                    {currency}
                  </Button>
                ))}
              </div>
            </div>
            <div className="space-y-2">
              <Label htmlFor="account_number">{t('common:accountNumber')} <span className="text-muted-foreground font-normal">{t('common:optional')}</span></Label>
              <Input
                id="account_number"
                placeholder={t('accountNumberPlaceholder')}
                value={accountData.account_number}
                onChange={(e) => setAccountData({ ...accountData, account_number: e.target.value })}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="sort_code">{t('common:sortCode')} <span className="text-muted-foreground font-normal">{t('common:optional')}</span></Label>
              <Input
                id="sort_code"
                placeholder={t('sortCodePlaceholder')}
                value={accountData.sort_code}
                onChange={(e) => setAccountData({ ...accountData, sort_code: e.target.value })}
              />
            </div>
            <div className="space-y-2">
              <Label htmlFor="detail">{t('accountDetail')}</Label>
              <textarea
                id="detail"
                className="flex min-h-[80px] w-full rounded-md border border-zinc-200 bg-transparent px-3 py-2 text-sm shadow-sm placeholder:text-zinc-500 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-950 disabled:cursor-not-allowed disabled:opacity-50 dark:border-zinc-800 dark:placeholder:text-zinc-400 dark:focus-visible:ring-zinc-300"
                placeholder={t('accountDetailPlaceholder')}
                value={accountData.detail}
                onChange={(e) => setAccountData({ ...accountData, detail: e.target.value })}
              />
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-6">
            <p className="text-sm text-muted-foreground">{t('addFirstPositionHint')}</p>
            <div className="space-y-4 border-t pt-4">
                <div className="space-y-2">
                  <Label>{t('positionName')}</Label>
                  <Input
                    placeholder={t('positionNamePlaceholder')}
                    value={positionData.name}
                    onChange={(e) => setPositionData({ ...positionData, name: e.target.value })}
                  />
                </div>
                <div className="space-y-2">
                  <Label>{t('common:type')}</Label>
                  <Select value={positionData.type} onValueChange={(v) => setPositionData({ ...positionData, type: v })}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="asset">{t('common:asset')}</SelectItem>
                      <SelectItem value="liability">{t('common:liability')}</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
                {positionData.type === 'asset' && (
                  <div className="space-y-2">
                    <Label>{t('common:assetType')}</Label>
                    <Select value={positionData.asset_type || ''} onValueChange={(v) => setPositionData({ ...positionData, asset_type: v })}>
                      <SelectTrigger>
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {assetTypes.map((at) => (
                          <SelectItem key={at.value} value={at.value}>{at.label}</SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                )}
                {positionData.type === 'liability' && (
                  <div className="space-y-2">
                    <Label>{t('common:liabilityType')}</Label>
                    <Select value={positionData.liability_type || ''} onValueChange={(v) => setPositionData({ ...positionData, liability_type: v })}>
                      <SelectTrigger>
                        <SelectValue placeholder={t('common:selectType')} />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="credit_card">{t('common:creditCard')}</SelectItem>
                        <SelectItem value="mortgage">{t('common:mortgage')}</SelectItem>
                        <SelectItem value="loan">{t('common:loan')}</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                )}
                <div className="space-y-2">
                  <Label>{t('common:value')}</Label>
                  <Input
                    type="number"
                    min="0"
                    placeholder="0.00"
                    value={positionData.value || ''}
                    onChange={(e) => setPositionData({ ...positionData, value: Number(e.target.value) })}
                  />
                </div>
                <div className="space-y-2">
                  <Label>{t('common:currency')}</Label>
                  <Select value={positionData.currency} onValueChange={(v) => setPositionData({ ...positionData, currency: v })}>
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {currencies.map((c) => (
                        <SelectItem key={c} value={c}>{c}</SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <div className="space-y-2">
                  <Label>{t('common:interestRatePercent')} <span className="text-muted-foreground font-normal">{t('common:optional')}</span></Label>
                  <Input
                    type="number"
                    min="0"
                    step="0.01"
                    placeholder={t('interestRatePlaceholder')}
                    value={positionData.interest_rate ?? ''}
                    onChange={(e) => setPositionData({ ...positionData, interest_rate: e.target.value ? Number(e.target.value) : null })}
                  />
                </div>
              </div>
          </div>
        )}

        <div className="flex justify-between mt-6">
          <Button variant="outline" onClick={step === 0 ? onCancel : handleBack}>
            {step === 0 ? t('common:cancel') : t('common:back')}
          </Button>
          <div className="flex gap-2">
            <Button
              onClick={handleNext}
              disabled={
                step === 1 && (!accountData.name.trim() || !accountData.institution.trim())
              }
            >
              {step === 2 ? t('createAccount') : t('common:next')}
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}
