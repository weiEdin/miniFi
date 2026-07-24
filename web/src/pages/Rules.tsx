import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useQueryClient } from '@tanstack/react-query';
import { useRuleTypes } from '../hooks/useRuleTypes';
import { useRuleInstances } from '../hooks/useRuleInstances';
import { useAssets } from '../hooks/useAssets';
import { api } from '../lib/api';
import { RuleTypeList } from '../components/rules/RuleTypeList';
import { RuleInstanceList } from '../components/rules/RuleInstanceList';
import { RuleTypeForm } from '../components/rules/RuleTypeForm';
import { RuleInstanceForm } from '../components/rules/RuleInstanceForm';
import { Skeleton } from '../components/ui/skeleton';

interface RuleType {
  rule_id: string;
  rule_type: string;
  unit: string;
  default_value: number;
  scope: string;
  description: string;
  related_analyzer: string;
}

interface RuleInstance {
  id: string;
  account_id: string;
  rule_id: string;
  value: number;
}

export function Rules() {
  const { t } = useTranslation('rules');
  const queryClient = useQueryClient();
  const { data: ruleTypesData, isLoading: typesLoading } = useRuleTypes();
  const { data: instancesData, isLoading: instancesLoading } = useRuleInstances();
  const { data: assetsData } = useAssets();

  const [typeFormOpen, setTypeFormOpen] = useState(false);
  const [instanceFormOpen, setInstanceFormOpen] = useState(false);
  const [selectedRuleType, setSelectedRuleType] = useState<RuleType | null>(null);
  const [selectedInstance, setSelectedInstance] = useState<RuleInstance | null>(null);

  if (typesLoading || instancesLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-64" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  const accounts = (assetsData?.accounts || []).map(a => ({ id: a.id, name: a.name }));
  const ruleTypes = ruleTypesData?.rule_types || [];

  const handleSaveRuleType = async (data: RuleType) => {
    if (selectedRuleType) {
      await api.ruleTypes.update(selectedRuleType.rule_id, data);
    } else {
      await api.ruleTypes.create(data);
    }
    queryClient.invalidateQueries({ queryKey: ['rule-types'] });
  };

  const handleSaveInstance = async (data: { account_id: string; rule_id: string; value: number }) => {
    if (selectedInstance) {
      await api.ruleInstances.update(selectedInstance.id, data);
    } else {
      await api.ruleInstances.create(data);
    }
    queryClient.invalidateQueries({ queryKey: ['rule-instances'] });
  };

  const handleDeleteRuleType = async (ruleId: string) => {
    await api.ruleTypes.delete(ruleId);
    queryClient.invalidateQueries({ queryKey: ['rule-types'] });
  };

  const handleDeleteInstance = async (instanceId: string) => {
    await api.ruleInstances.delete(instanceId);
    queryClient.invalidateQueries({ queryKey: ['rule-instances'] });
  };

  const handleEditRuleType = (rule: RuleType) => {
    setSelectedRuleType(rule);
    setTypeFormOpen(true);
  };

  const handleAddRuleType = () => {
    setSelectedRuleType(null);
    setTypeFormOpen(true);
  };

  const handleEditInstance = (instance: RuleInstance) => {
    setSelectedInstance(instance);
    setInstanceFormOpen(true);
  };

  const handleAddInstance = () => {
    setSelectedInstance(null);
    setInstanceFormOpen(true);
  };

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">{t('title')}</h1>
      
      <RuleTypeList
        ruleTypes={ruleTypes}
        onEdit={handleEditRuleType}
        onDelete={handleDeleteRuleType}
        onAdd={handleAddRuleType}
      />
      
      <RuleInstanceList
        instances={instancesData?.rule_instances || []}
        onEdit={handleEditInstance}
        onDelete={handleDeleteInstance}
        onAdd={handleAddInstance}
      />

      <RuleTypeForm
        open={typeFormOpen}
        onOpenChange={setTypeFormOpen}
        ruleType={selectedRuleType}
        onSave={handleSaveRuleType}
      />

      <RuleInstanceForm
        open={instanceFormOpen}
        onOpenChange={setInstanceFormOpen}
        instance={selectedInstance}
        accounts={accounts}
        ruleTypes={ruleTypes}
        onSave={handleSaveInstance}
      />
    </div>
  );
}
