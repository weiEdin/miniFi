import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { CountryCombobox } from '../ui/country-combobox';
import { CurrencySelect } from '../ui/currency-select';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '../ui/dialog';
import { useSettings } from '../../hooks/useSettings';
import { DEFAULT_CURRENCIES } from '../../lib/currency';
import type { AccountData } from '../../hooks/useAccounts';

interface EditAccountDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  account: AccountData | null;
  onSave: (id: string, data: Partial<AccountData>) => void;
}

export function EditAccountDialog({ open, onOpenChange, account, onSave }: EditAccountDialogProps) {
  const { t } = useTranslation(['accounts', 'common']);
  const { data: settings } = useSettings();
  const currencies = settings?.supported_currencies ?? DEFAULT_CURRENCIES;
  const [name, setName] = useState('');
  const [institution, setInstitution] = useState('');
  const [country, setCountry] = useState('');
  const [accountType, setAccountType] = useState('');
  const [currency, setCurrency] = useState('');
  const [detail, setDetail] = useState('');
  const [accountNumber, setAccountNumber] = useState('');
  const [sortCode, setSortCode] = useState('');

  useEffect(() => {
    if (account) {
      setName(account.name);
      setInstitution(account.institution || '');
      setCountry(account.country || '');
      setAccountType(account.account_type);
      setCurrency(account.currency);
      setDetail(account.detail || '');
      setAccountNumber(account.account_number || '');
      setSortCode(account.sort_code || '');
    }
  }, [account, open]);

  const handleSubmit = () => {
    if (account && name && accountType && currency) {
      onSave(account.id, {
        name,
        institution,
        country,
        account_type: accountType,
        currency,
        detail,
        account_number: accountNumber,
        sort_code: sortCode,
      });
      onOpenChange(false);
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-h-[85vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>{t('editAccount')}</DialogTitle>
        </DialogHeader>
        <div className="space-y-4 py-4">
          <div className="space-y-2">
            <label className="text-sm font-medium">{t('accountName')}</label>
            <Input
              placeholder={t('accountNamePlaceholder')}
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">{t('common:institution')}</label>
            <Input
              placeholder={t('institutionPlaceholder')}
              value={institution}
              onChange={(e) => setInstitution(e.target.value)}
            />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">{t('common:country')}</label>
            <CountryCombobox
              value={country}
              onValueChange={setCountry}
              placeholder={t('common:selectCountry')}
            />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">{t('common:accountType')}</label>
            <Select value={accountType} onValueChange={setAccountType}>
              <SelectTrigger>
                <SelectValue placeholder={t('common:selectType')} />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="current">{t('current')}</SelectItem>
                <SelectItem value="savings">{t('savings')}</SelectItem>
                <SelectItem value="investment">{t('investment')}</SelectItem>
                <SelectItem value="pension">{t('pension')}</SelectItem>
                <SelectItem value="property">{t('property')}</SelectItem>
                <SelectItem value="insurance">{t('insurance')}</SelectItem>
                <SelectItem value="commodity">{t('commodity')}</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">{t('common:currency')}</label>
            <CurrencySelect
              value={currency}
              onValueChange={setCurrency}
              currencies={currencies}
              placeholder={t('common:selectCurrency')}
            />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">{t('common:accountNumber')} <span className="text-muted-foreground font-normal">{t('common:optional')}</span></label>
            <Input
              placeholder={t('accountNumberPlaceholder')}
              value={accountNumber}
              onChange={(e) => setAccountNumber(e.target.value)}
            />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">{t('common:sortCode')} <span className="text-muted-foreground font-normal">{t('common:optional')}</span></label>
            <Input
              placeholder={t('sortCodePlaceholder')}
              value={sortCode}
              onChange={(e) => setSortCode(e.target.value)}
            />
          </div>
          <div className="space-y-2">
            <label className="text-sm font-medium">{t('accountDetail')}</label>
            <textarea
              className="flex min-h-[80px] w-full rounded-md border border-zinc-200 bg-transparent px-3 py-2 text-sm shadow-sm placeholder:text-zinc-500 focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-zinc-950 disabled:cursor-not-allowed disabled:opacity-50 dark:border-zinc-800 dark:placeholder:text-zinc-400 dark:focus-visible:ring-zinc-300"
              placeholder={t('accountDetailPlaceholder')}
              value={detail}
              onChange={(e) => setDetail(e.target.value)}
            />
          </div>
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)}>{t('common:cancel')}</Button>
          <Button onClick={handleSubmit}>{t('common:save')}</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
