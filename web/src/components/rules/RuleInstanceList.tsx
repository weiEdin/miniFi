import { useTranslation } from 'react-i18next';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import type { RuleInstance } from '../../hooks/useRuleInstances';

interface RuleInstanceListProps {
  instances: RuleInstance[];
  onEdit: (instance: RuleInstance) => void;
  onDelete: (instanceId: string) => void;
  onAdd: () => void;
}

export function RuleInstanceList({ instances, onEdit, onDelete, onAdd }: RuleInstanceListProps) {
  const { t } = useTranslation('rules');

  const grouped = instances.reduce((acc, instance) => {
    if (!acc[instance.account_id]) {
      acc[instance.account_id] = [];
    }
    acc[instance.account_id].push(instance);
    return acc;
  }, {} as Record<string, RuleInstance[]>);

  return (
    <Card>
      <CardHeader className="flex flex-row items-center justify-between">
        <CardTitle>{t('ruleInstances')}</CardTitle>
        <Button size="sm" onClick={onAdd}>+ {t('addInstance')}</Button>
      </CardHeader>
      <CardContent>
        <div className="space-y-6">
          {Object.entries(grouped).map(([accountId, accountInstances]) => (
            <div key={accountId}>
              <h3 className="font-medium mb-2">{accountId}</h3>
              <div className="space-y-2">
                {accountInstances.map((instance) => (
                  <div key={instance.id} className="flex items-center justify-between p-3 border rounded-lg">
                    <div>
                      <div className="font-medium">{instance.rule_id}</div>
                      <div className="text-sm text-muted-foreground">{t('value')}: {instance.value}</div>
                    </div>
                    <div className="flex gap-2">
                      <Button variant="ghost" size="sm" onClick={() => onEdit(instance)}>{t('common:edit')}</Button>
                      <Button variant="ghost" size="sm" onClick={() => onDelete(instance.id)}>{t('common:delete')}</Button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </CardContent>
    </Card>
  );
}
