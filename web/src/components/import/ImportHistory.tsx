import { useTranslation } from 'react-i18next';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Badge } from '../ui/badge';

interface ImportRecord {
  date: string;
  filename: string;
  records: number;
  status: 'success' | 'failed';
}

interface ImportHistoryProps {
  records: ImportRecord[];
}

export function ImportHistory({ records }: ImportHistoryProps) {
  const { t } = useTranslation('import');

  return (
    <Card>
      <CardHeader>
        <CardTitle>{t('importHistory')}</CardTitle>
      </CardHeader>
      <CardContent>
        {records.length === 0 ? (
          <p className="text-muted-foreground text-center py-4">{t('noImportHistory')}</p>
        ) : (
          <div className="space-y-2">
            {records.map((record, index) => (
              <div key={index} className="flex items-center justify-between p-3 border rounded-lg">
                <div>
                  <div className="font-medium">{record.filename}</div>
                  <div className="text-sm text-muted-foreground">{record.date}</div>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-sm">{t('recordCount', { count: record.records })}</span>
                  <Badge variant={record.status === 'success' ? 'default' : 'destructive'}>
                    {record.status}
                  </Badge>
                </div>
              </div>
            ))}
          </div>
        )}
      </CardContent>
    </Card>
  );
}
