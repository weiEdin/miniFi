import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { CurrencySelect } from '../ui/currency-select';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { useAssetTypes } from '../../hooks/useAssetTypes';
import { useSettings } from '../../hooks/useSettings';
import { getAssetTypesSorted } from '../../lib/assetTypes';
import { DEFAULT_CURRENCIES } from '../../lib/currency';

const ASSET_TYPE_TRANSLATIONS: Record<string, string> = {
  cash: 'cash',
  equity: 'equity',
  fixed_income: 'fixedIncome',
  real_estate: 'realEstate',
  pension: 'pension',
  commodity: 'commodity',
  alternative: 'alternative',
};

interface ManualEntryProps {
  accountId: string;
  accountCurrency: string;
  onSubmit: (data: {
    asset_type: string;
    name: string;
    value: number;
    currency: string;
  }) => void;
}

export function ManualEntry({ accountId: _accountId, accountCurrency, onSubmit }: ManualEntryProps) {
  const { t } = useTranslation('import');
  const { t: tCommon } = useTranslation('common');
  const { data: config } = useAssetTypes();
  const { data: settings } = useSettings();
  const currencies = settings?.supported_currencies ?? DEFAULT_CURRENCIES;
  const [assetType, setAssetType] = useState('cash');
  const [name, setName] = useState('');
  const [value, setValue] = useState('');
  const [currency, setCurrency] = useState(accountCurrency);

  const orderedTypeEntries = config ? getAssetTypesSorted(config) : [];

  const handleSubmit = () => {
    if (name && value) {
      onSubmit({
        asset_type: assetType,
        name,
        value: parseFloat(value),
        currency,
      });
      setName('');
      setValue('');
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle>{t('manualEntry')}</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <Select value={assetType} onValueChange={setAssetType}>
          <SelectTrigger>
            <SelectValue placeholder={tCommon('assetType')} />
          </SelectTrigger>
          <SelectContent>
            {orderedTypeEntries.map((type) => (
              <SelectItem key={type.key} value={type.key}>
                {ASSET_TYPE_TRANSLATIONS[type.key] ? tCommon(ASSET_TYPE_TRANSLATIONS[type.key]) : type.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        <Input
          placeholder={t('assetName')}
          value={name}
          onChange={(e) => setName(e.target.value)}
        />

        <Input
          type="number"
          min="0"
          placeholder={t('value')}
          value={value}
          onChange={(e) => setValue(e.target.value)}
        />

        <CurrencySelect value={currency} onValueChange={setCurrency} currencies={currencies} placeholder={tCommon('currency')} />

        <Button onClick={handleSubmit} className="w-full">{t('saveEntry')}</Button>
      </CardContent>
    </Card>
  );
}
