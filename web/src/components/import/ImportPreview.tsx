import { useTranslation } from 'react-i18next';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Button } from '../ui/button';
import { Badge } from '../ui/badge';

interface PreviewRow {
  date: string;
  description: string;
  amount: number;
  category?: string;
}

interface ImportPreviewProps {
  fileName: string;
  rows: PreviewRow[];
  onConfirm: () => void;
  onCancel: () => void;
}

export function ImportPreview({ fileName, rows, onConfirm, onCancel }: ImportPreviewProps) {
  const { t } = useTranslation('import');

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center justify-between">
          <span>{t('importPreview')}</span>
          <Badge variant="secondary">{t('recordCount', { count: rows.length })}</Badge>
        </CardTitle>
        <p className="text-sm text-muted-foreground">{fileName}</p>
      </CardHeader>
      <CardContent>
        <div className="border rounded-lg overflow-hidden">
          <table className="w-full text-sm">
            <thead>
              <tr className="bg-muted">
                <th className="text-left p-2">{t('date')}</th>
                <th className="text-left p-2">{t('description')}</th>
                <th className="text-right p-2">{t('amount')}</th>
                {rows[0]?.category && <th className="text-left p-2">{t('category')}</th>}
              </tr>
            </thead>
            <tbody>
              {rows.slice(0, 10).map((row, index) => (
                <tr key={index} className="border-t">
                  <td className="p-2">{row.date}</td>
                  <td className="p-2">{row.description}</td>
                  <td className="p-2 text-right">{row.amount.toFixed(2)}</td>
                  {row.category && <td className="p-2">{row.category}</td>}
                </tr>
              ))}
            </tbody>
          </table>
          {rows.length > 10 && (
            <div className="p-2 text-center text-sm text-muted-foreground border-t">
              {t('moreRows', { count: rows.length - 10 })}
            </div>
          )}
        </div>
        <div className="flex justify-end gap-2 mt-4">
          <Button variant="outline" onClick={onCancel}>{t('common:cancel')}</Button>
          <Button onClick={onConfirm}>{t('confirmImport')}</Button>
        </div>
      </CardContent>
    </Card>
  );
}
