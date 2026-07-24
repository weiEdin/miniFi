import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export interface RuleInstance {
  id: string;
  account_id: string;
  rule_id: string;
  value: number;
}

export function useRuleInstances(accountId?: string) {
  return useQuery<{ rule_instances: RuleInstance[] }>({
    queryKey: ['rule-instances', accountId],
    queryFn: () => api.ruleInstances.list(accountId) as Promise<{ rule_instances: RuleInstance[] }>,
  });
}
