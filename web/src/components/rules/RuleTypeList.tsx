import { useTranslation } from 'react-i18next';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import type { RuleType } from '../../hooks/useRuleTypes';

interface RuleTypeListProps {
  ruleTypes: RuleType[];
  onEdit: (rule: RuleType) => void;
  onDelete: (ruleId: string) => void;
  onAdd: () => void;
}

export function RuleTypeList({ ruleTypes, onEdit, onDelete, onAdd }: RuleTypeListProps) {
  const { t } = useTranslation('rules');

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>{t('ruleTypes')}</CardTitle>
        <Button size="sm" onClick={onAdd}>+ {t('addRuleType')}</Button>
      </CardHeader>
      <CardContent>
        <div className="space-y-4">
          {ruleTypes.map((rule) => (
            <div key={rule.rule_id} className="flex items-center justify-between p-4 border rounded-lg">
              <div>
                <div className="font-medium">{rule.rule_id}</div>
                <div className="text-sm text-muted-foreground">{rule.description}</div>
                <div className="flex gap-2 mt-2">
                  <Badge variant="outline">{rule.rule_type}</Badge>
                  <Badge variant="outline">{rule.unit}</Badge>
                  <Badge variant="outline">{rule.scope}</Badge>
                  {rule.related_analyzer && (
                    <Badge variant="secondary">{rule.related_analyzer}</Badge>
                  )}
                </div>
              </div>
              <div className="flex items-center gap-2">
                <div className="text-right mr-4">
                  <div className="text-sm text-muted-foreground">{t('default')}</div>
                  <div className="font-medium">{rule.default_value}</div>
                </div>
                <Button variant="ghost" size="sm" onClick={() => onEdit(rule)}>{t('common:edit')}</Button>
                <Button variant="ghost" size="sm" onClick={() => onDelete(rule.rule_id)}>{t('common:delete')}</Button>
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
