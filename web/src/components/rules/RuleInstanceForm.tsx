import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '../ui/dialog';

interface RuleInstance {
  id: string;
  account_id: string;
  rule_id: string;
  value: number;
}

interface RuleInstanceFormProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  instance?: RuleInstance | null;
  accounts: Array<{ id: string; name: string }>;
  ruleTypes: Array<{ rule_id: string; description: string }>;
  onSave: (data: {
    account_id: string;
    rule_id: string;
    value: number;
  }) => void;
}

export function RuleInstanceForm({ open, onOpenChange, instance, accounts, ruleTypes, onSave }: RuleInstanceFormProps) {
  const { t } = useTranslation('rules');
  const [accountId, setAccountId] = useState('');
  const [ruleId, setRuleId] = useState('');
  const [value, setValue] = useState('');

  useEffect(() => {
    if (instance) {
      setAccountId(instance.account_id);
      setRuleId(instance.rule_id);
      setValue(String(instance.value));
    } else {
      setAccountId('');
      setRuleId('');
      setValue('');
    }
  }, [instance, open]);

  const handleSubmit = () => {
    if (accountId && ruleId && value) {
      onSave({
        account_id: accountId,
        rule_id: ruleId,
        value: parseFloat(value),
      });
      onOpenChange(false);
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent>
        <DialogHeader>
          <DialogTitle>{instance ? t('editRuleInstance') : t('addRuleInstance')}</DialogTitle>
        </DialogHeader>
        <div className="space-y-4 py-4">
          <Select value={accountId} onValueChange={setAccountId}>
            <SelectTrigger disabled={!!instance}>
              <SelectValue placeholder={t('selectAccount')} />
            </SelectTrigger>
            <SelectContent>
              {accounts.map((account) => (
                <SelectItem key={account.id} value={account.id}>
                  {account.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          <Select value={ruleId} onValueChange={setRuleId}>
            <SelectTrigger>
              <SelectValue placeholder={t('selectRuleType')} />
            </SelectTrigger>
            <SelectContent>
              {ruleTypes.map((rule) => (
                <SelectItem key={rule.rule_id} value={rule.rule_id}>
                  {rule.rule_id} - {rule.description}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>

          <Input
            type="number"
            min="0"
            placeholder={t('value')}
            value={value}
            onChange={(e) => setValue(e.target.value)}
          />
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={() => onOpenChange(false)}>{t('common:cancel')}</Button>
          <Button onClick={handleSubmit}>{t('common:save')}</Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
