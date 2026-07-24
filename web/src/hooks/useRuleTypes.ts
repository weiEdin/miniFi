import { useQuery } from '@tanstack/react-query';
import { api } from '../lib/api';

export interface RuleType {
  rule_id: string;
  rule_type: string;
  unit: string;
  default_value: number;
  scope: string;
  description: string;
  related_analyzer: string;
}

export function useRuleTypes() {
  return useQuery<{ rule_types: RuleType[] }>({
    queryKey: ['rule-types'],
    queryFn: () => api.ruleTypes.list() as Promise<{ rule_types: RuleType[] }>,
  });
}
