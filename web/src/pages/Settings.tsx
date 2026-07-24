import { useTranslation } from 'react-i18next';
import { useSettings, useUpdateSettings } from '../hooks/useSettings';
import { SettingsForm } from '../components/settings/SettingsForm';
import { Skeleton } from '../components/ui/skeleton';

export function Settings() {
  const { t } = useTranslation('settings');
  const { data: settings, isLoading } = useSettings();
  const updateSettings = useUpdateSettings();

  if (isLoading) {
    return <Skeleton className="h-64" />;
  }

  if (!settings) {
    return <div>{t('failedToLoad')}</div>;
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">{t('title')}</h1>
      <SettingsForm
        settings={settings}
        onSave={(data) => updateSettings.mutate(data)}
        isSaving={updateSettings.isPending}
      />
    </div>
  );
}
