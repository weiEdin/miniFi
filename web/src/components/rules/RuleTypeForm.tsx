import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../ui/select';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '../ui/dialog';

interface RuleType {
  rule_id: string;
  rule_type: string;
  unit: string;
  default_value: number;
  scope: string;
  description: string;
  related_analyzer: string;
}

interface RuleTypeFormProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  ruleType?: RuleType | null;
  onSave: (data: RuleType) => void;
}

export function RuleTypeForm({ open, onOpenChange, ruleType, onSave }: RuleTypeFormProps) {
  const { t } = useTranslation('rules');
  const [ruleId, setRuleId] = useState('');
  const [ruleTypeValue, setRuleTypeValue] = useState('threshold');
  const [unit, setUnit] = useState('currency');
  const [defaultValue, setDefaultValue] = useState('');
  const [scope, setScope] = useState('global');
  const [description, setDescription] = useState('');
  const [relatedAnalyzer, setRelatedAnalyzer] = useState('');

  useEffect(() => {
    if (ruleType) {
      setRuleId(ruleType.rule_id);
      setRuleTypeValue(ruleType.rule_type);
      setUnit(ruleType.unit);
      setDefaultValue(String(ruleType.default_value));
      setScope(ruleType.scope);
      setDescription(ruleType.description);
      setRelatedAnalyzer(ruleType.related_analyzer);
    } else {
      setRuleId('');
      setRuleTypeValue('threshold');
      setUnit('currency');
      setDefaultValue('');
      setScope('global');
      setDescription('');
      setRelatedAnalyzer('');
    }
  }, [ruleType, open]);

  const handleSubmit = () => {
    if (ruleId && defaultValue) {
      onSave({
        rule_id: ruleId,
        rule_type: ruleTypeValue,
        unit,
        default_value: parseFloat(defaultValue),
        scope,
        description,
        related_analyzer: relatedAnalyzer,
      });
      onOpenChange(false);
    }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-md">
        <DialogHeader>
          <DialogTitle>{ruleType ? t('editRuleType') : t('addRuleType')}</DialogTitle>
        </DialogHeader>
        <div className="space-y-4 py-4">
          <Input
            placeholder={t('ruleIdPlaceholder')}
            value={ruleId}
            onChange={(e) => setRuleId(e.target.value)}
            disabled={!!ruleType}
          />
          
          <Select value={ruleTypeValue} onValueChange={setRuleTypeValue}>
            <SelectTrigger>
              <SelectValue placeholder={t('ruleType')} />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="threshold">{t('threshold')}</SelectItem>
              <SelectItem value="staleness">{t('staleness')}</SelectItem>
              <SelectItem value="ratio">{t('ratio')}</SelectItem>
            </SelectContent>
          </Select>

          <Select value={unit} onValueChange={setUnit}>
            <SelectTrigger>
              <SelectValue placeholder={t('unit')} />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="currency">{t('currencyUnit')}</SelectItem>
              <SelectItem value="percent">{t('percent')}</SelectItem>
              <SelectItem value="days">{t('days')}</SelectItem>
              <SelectItem value="months">{t('months')}</SelectItem>
            </SelectContent>
          </Select>

          <Input
            type="number"
            min="0"
            placeholder={t('defaultValue')}
            value={defaultValue}
            onChange={(e) => setDefaultValue(e.target.value)}
          />

          <Select value={scope} onValueChange={setScope}>
            <SelectTrigger>
              <SelectValue placeholder={t('scope')} />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="global">{t('global')}</SelectItem>
              <SelectItem value="account">{t('account')}</SelectItem>
            </SelectContent>
          </Select>

          <Input
            placeholder={t('description')}
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />

          <Input
            placeholder={t('relatedAnalyzerPlaceholder')}
            value={relatedAnalyzer}
            onChange={(e) => setRelatedAnalyzer(e.target.value)}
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
