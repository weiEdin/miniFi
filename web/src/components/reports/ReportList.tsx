import { useTranslation } from 'react-i18next';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';
import type { Report } from '../../hooks/useReports';

interface ReportListProps {
  reports: Report[];
  onGenerate: (id: string) => void;
  onView: (id: string) => void;
  onExport: (id: string) => void;
}

export function ReportList({ reports, onGenerate, onView, onExport }: ReportListProps) {
  const { t } = useTranslation('reports');

  return (
    <div className="space-y-4">
      {reports.map((report) => (
        <Card key={report.id}>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-lg">{report.name}</CardTitle>
            <Badge variant={report.status === 'ready' ? 'default' : 'secondary'}>
              {report.status}
            </Badge>
          </CardHeader>
          <CardContent>
            <div className="flex items-center justify-between">
              <div className="text-sm text-muted-foreground">
                {t('lastGenerated')}: {report.last_generated || t('never')}
              </div>
              <div className="flex gap-2">
                <Button variant="outline" size="sm" onClick={() => onView(report.id)}>{t('view')}</Button>
                <Button variant="outline" size="sm" onClick={() => onGenerate(report.id)}>{t('generate')}</Button>
                <Button variant="outline" size="sm" onClick={() => onExport(report.id)}>{t('exportPdf')}</Button>
              </div>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
