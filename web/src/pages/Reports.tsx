import { useTranslation } from 'react-i18next';
import { useReports } from '../hooks/useReports';
import { ReportList } from '../components/reports/ReportList';
import { Skeleton } from '../components/ui/skeleton';

export function Reports() {
  const { t } = useTranslation('reports');
  const { data, isLoading } = useReports();

  if (isLoading) {
    return <Skeleton className="h-64" />;
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">{t('title')}</h1>
      <ReportList
        reports={data || []}
        onGenerate={(id) => console.log('Generate', id)}
        onView={(id) => console.log('View', id)}
        onExport={(id) => console.log('Export', id)}
      />
    </div>
  );
}
