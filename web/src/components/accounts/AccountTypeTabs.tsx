import { useTranslation } from 'react-i18next';

interface AccountTypeTabsProps {
  activeType: string;
  onTypeChange: (type: string) => void;
  typeCounts: Record<string, number>;
}

export function AccountTypeTabs({ activeType, onTypeChange, typeCounts }: AccountTypeTabsProps) {
  const { t } = useTranslation('accounts');

  const ACCOUNT_TYPES = [
    { key: 'all', label: t('all'), color: '' },
    { key: 'current', label: t('current'), color: 'bg-blue-100 text-blue-700 hover:bg-blue-200' },
    { key: 'savings', label: t('savings'), color: 'bg-emerald-100 text-emerald-700 hover:bg-emerald-200' },
    { key: 'investment', label: t('investment'), color: 'bg-purple-100 text-purple-700 hover:bg-purple-200' },
    { key: 'pension', label: t('pension'), color: 'bg-indigo-100 text-indigo-700 hover:bg-indigo-200' },
    { key: 'mortgage', label: t('mortgage'), color: 'bg-red-100 text-red-700 hover:bg-red-200' },
    { key: 'credit_card', label: t('creditCard'), color: 'bg-orange-100 text-orange-700 hover:bg-orange-200' },
    { key: 'property', label: t('property'), color: 'bg-amber-100 text-amber-700 hover:bg-amber-200' },
    { key: 'insurance', label: t('insurance'), color: 'bg-teal-100 text-teal-700 hover:bg-teal-200' },
    { key: 'commodity', label: t('commodity'), color: 'bg-cyan-100 text-cyan-700 hover:bg-cyan-200' },
  ];

  return (
    <div className="flex flex-wrap gap-2">
      {ACCOUNT_TYPES.map((type) => {
        const isActive = activeType === type.key;
        const baseClass = type.color || 'bg-muted text-muted-foreground hover:bg-muted/80';
        return (
          <button
            key={type.key}
            onClick={() => onTypeChange(type.key)}
            className={`px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
              isActive
                ? 'bg-primary text-primary-foreground'
                : baseClass
            }`}
          >
            {type.label}
            {typeCounts[type.key] !== undefined && (
              <span className="ml-1.5">({typeCounts[type.key]})</span>
            )}
          </button>
        );
      })}
    </div>
  );
}
