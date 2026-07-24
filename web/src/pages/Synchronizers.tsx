import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useSynchronizers, useCreateSynchronizer, useUpdateSynchronizer, useDeleteSynchronizer, usePreviewSynchronizer, useSyncSynchronizer, useSyncHistory } from '../hooks/useSynchronizers';
import type { SynchronizerConfig, SyncPreview } from '../hooks/useSynchronizers';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogFooter } from '../components/ui/dialog';
import { Input } from '../components/ui/input';
import { Label } from '../components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { Skeleton } from '../components/ui/skeleton';
import { Switch } from '../components/ui/switch';
import { Badge } from '../components/ui/badge';
import { Plus, RefreshCw, Trash2, Edit, History } from 'lucide-react';

export function Synchronizers() {
  const { t } = useTranslation('sync');
  const { data, isLoading } = useSynchronizers();
  const createSynchronizer = useCreateSynchronizer();
  const updateSynchronizer = useUpdateSynchronizer();
  const deleteSynchronizer = useDeleteSynchronizer();
  const previewSynchronizer = usePreviewSynchronizer();
  const syncSynchronizer = useSyncSynchronizer();

  const [showDialog, setShowDialog] = useState(false);
  const [showConfirmDialog, setShowConfirmDialog] = useState(false);
  const [editingConfig, setEditingConfig] = useState<SynchronizerConfig | null>(null);
  const [formData, setFormData] = useState({
    name: '',
    provider: 'ibkr',
    token: '',
    query_id: '',
    url: 'https://gdcdyn.interactivebrokers.com/Universal/servlet',
    is_active: true,
  });
  const [previewData, setPreviewData] = useState<SyncPreview | null>(null);
  const [syncResult, setSyncResult] = useState<any>(null);
  const [syncingId, setSyncingId] = useState<string | null>(null);
  const [showHistoryDialog, setShowHistoryDialog] = useState(false);
  const [historyId, setHistoryId] = useState<string | null>(null);
  const [deleteConfirmOpen, setDeleteConfirmOpen] = useState(false);
  const [deleteTargetId, setDeleteTargetId] = useState<string | null>(null);
  const { data: historyData } = useSyncHistory(historyId || '');

  if (isLoading) {
    return <Skeleton className="h-64" />;
  }

  const synchronizers = data?.synchronizers || [];

  const handleSubmit = async () => {
    try {
      if (editingConfig) {
        await updateSynchronizer.mutateAsync({ id: editingConfig.id, data: formData });
      } else {
        await createSynchronizer.mutateAsync(formData);
      }
      setShowDialog(false);
      setEditingConfig(null);
      resetForm();
    } catch (error) {
      console.error('Failed to save synchronizer:', error);
    }
  };

  const handleEdit = (config: SynchronizerConfig) => {
    setEditingConfig(config);
    setFormData({
      name: config.name,
      provider: config.provider,
      token: config.token,
      query_id: config.query_id,
      url: config.url,
      is_active: config.is_active,
    });
    setShowDialog(true);
  };

  const handleDelete = async (id: string) => {
    setDeleteTargetId(id);
    setDeleteConfirmOpen(true);
  };

  const confirmDelete = async () => {
    if (!deleteTargetId) return;
    await deleteSynchronizer.mutateAsync(deleteTargetId);
    setDeleteConfirmOpen(false);
    setDeleteTargetId(null);
  };

  const handleSync = async (id: string) => {
    setSyncingId(id);
    setSyncResult(null);
    setPreviewData(null);

    try {
      const response = await previewSynchronizer.mutateAsync(id) as { status: string; preview: SyncPreview };
      if (response.status === 'preview') {
        setPreviewData(response.preview);
        setShowConfirmDialog(true);
      }
    } catch (error: any) {
      console.error('Preview failed:', error);
      const errorMessage = error?.detail || error?.message || t('failedToFetchPreview');
      setSyncResult({ status: 'error', errors: [errorMessage] });
    }
  };

  const handleConfirmSync = async () => {
    if (!syncingId) return;

    try {
      const result = await syncSynchronizer.mutateAsync(syncingId);
      setSyncResult(result);
      setShowConfirmDialog(false);
      setPreviewData(null);
    } catch (error: any) {
      console.error('Sync failed:', error);
      const errorMessage = error?.detail || error?.message || t('syncFailed');
      setSyncResult({ status: 'error', errors: [errorMessage] });
    } finally {
      setSyncingId(null);
    }
  };

  const resetForm = () => {
    setFormData({
      name: '',
      provider: 'ibkr',
      token: '',
      query_id: '',
      url: 'https://gdcdyn.interactivebrokers.com/Universal/servlet',
      is_active: true,
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">{t('title')}</h1>
        <Button onClick={() => { resetForm(); setEditingConfig(null); setShowDialog(true); }}>
          <Plus className="mr-2 h-4 w-4" /> {t('addSynchronizer')}
        </Button>
      </div>

      {synchronizers.length === 0 ? (
        <Card>
          <CardContent className="py-8 text-center text-muted-foreground">
            {t('noSynchronizers')}
          </CardContent>
        </Card>
      ) : (
        <div className="grid gap-4">
          {synchronizers.map((config) => (
            <Card key={config.id}>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-lg">{config.name}</CardTitle>
                <div className="flex items-center gap-2">
                  <Switch
                    checked={config.is_active}
                    onCheckedChange={(checked) =>
                      updateSynchronizer.mutate({ id: config.id, data: { is_active: checked } })
                    }
                  />
                </div>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-4 text-sm">
                  <div>
                    <span className="text-muted-foreground">{t('provider')}:</span>{' '}
                    <Badge variant="outline">{config.provider.toUpperCase()}</Badge>
                  </div>
                  <div>
                    <span className="text-muted-foreground">{t('queryId')}:</span> {config.query_id}
                  </div>
                  <div>
                    <span className="text-muted-foreground">{t('common:account')}:</span> {config.account_id || t('notLinked')}
                  </div>
                  <div>
                    <span className="text-muted-foreground">{t('accountName')}:</span> {config.account_name || 'N/A'}
                  </div>
                  <div>
                    <span className="text-muted-foreground">{t('lastSync')}:</span>{' '}
                    {config.last_sync_at
                      ? new Date(config.last_sync_at).toLocaleString()
                      : t('never')}
                  </div>
                  {config.last_sync_status && (
                    <div>
                      <span className="text-muted-foreground">{t('status')}:</span>{' '}
                      <Badge variant={config.last_sync_status === 'success' ? 'default' : 'destructive'}>
                        {config.last_sync_status}
                      </Badge>
                    </div>
                  )}
                  {config.last_sync_error && (
                    <div className="col-span-2 text-destructive text-xs">
                      {config.last_sync_error}
                    </div>
                  )}
                </div>
                <div className="flex gap-2 mt-4">
                  <Button
                    size="sm"
                    onClick={() => handleSync(config.id)}
                    disabled={!config.is_active || (previewSynchronizer.isPending && syncingId === config.id)}
                  >
                    <RefreshCw className={`mr-2 h-4 w-4 ${previewSynchronizer.isPending && syncingId === config.id ? 'animate-spin' : ''}`} />
                    {t('syncNow')}
                  </Button>
                  <Button
                    size="sm"
                    variant="outline"
                    onClick={() => { setHistoryId(config.id); setShowHistoryDialog(true); }}
                  >
                    <History className="mr-2 h-4 w-4" /> {t('history')}
                  </Button>
                  <Button size="sm" variant="outline" onClick={() => handleEdit(config)}>
                    <Edit className="mr-2 h-4 w-4" /> {t('common:edit')}
                  </Button>
                  <Button size="sm" variant="destructive" onClick={() => handleDelete(config.id)}>
                    <Trash2 className="mr-2 h-4 w-4" /> {t('common:delete')}
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}

      {syncResult && (
        <Card className={syncResult.status === 'error' ? 'border-destructive' : ''}>
          <CardHeader>
            <CardTitle className="text-lg">{t('syncResult')}</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-3 gap-4 text-sm">
              <div>
                <span className="text-muted-foreground">{t('created')}:</span> {syncResult.created}
              </div>
              <div>
                <span className="text-muted-foreground">{t('updated')}:</span> {syncResult.updated}
              </div>
              <div>
                <span className="text-muted-foreground">{t('deleted')}:</span> {syncResult.deleted}
              </div>
            </div>
            {syncResult.errors && syncResult.errors.length > 0 && (
              <div className="mt-4 text-destructive text-sm">
                {syncResult.errors.map((error: string, i: number) => (
                  <div key={i}>{error}</div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      )}

      <Dialog open={showDialog} onOpenChange={setShowDialog}>
        <DialogContent className="max-h-[85vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>{editingConfig ? t('editSynchronizer') : t('addSynchronizer')}</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            <div className="space-y-2">
              <Label>{t('common:name')}</Label>
              <Input
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                placeholder={t('namePlaceholder')}
              />
            </div>
            <div className="space-y-2">
              <Label>{t('provider')}</Label>
              <Select
                value={formData.provider}
                onValueChange={(value) => setFormData({ ...formData, provider: value })}
              >
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="ibkr">{t('interactiveBrokers')}</SelectItem>
                </SelectContent>
              </Select>
            </div>
            <div className="space-y-2">
              <Label>{t('token')}</Label>
              <Input
                type="password"
                value={formData.token}
                onChange={(e) => setFormData({ ...formData, token: e.target.value })}
                placeholder={t('tokenPlaceholder')}
              />
            </div>
            <div className="space-y-2">
              <Label>{t('queryId')}</Label>
              <Input
                value={formData.query_id}
                onChange={(e) => setFormData({ ...formData, query_id: e.target.value })}
                placeholder={t('queryIdPlaceholder')}
              />
            </div>
            <div className="space-y-2">
              <Label>{t('apiUrl')}</Label>
              <Input
                value={formData.url}
                onChange={(e) => setFormData({ ...formData, url: e.target.value })}
              />
            </div>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setShowDialog(false)}>{t('common:cancel')}</Button>
            <Button onClick={handleSubmit} disabled={!formData.name || !formData.token || !formData.query_id}>
              {editingConfig ? t('common:update') : t('common:create')}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={showConfirmDialog} onOpenChange={setShowConfirmDialog}>
        <DialogContent className="max-h-[85vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>{t('confirmSync')}</DialogTitle>
          </DialogHeader>
          {previewData && (
            <div className="space-y-4">
              <div className="text-sm">
                <div className="font-medium">{t('common:account')}</div>
                <div className="text-muted-foreground">
                  {previewData.account_exists ? t('update') : t('create')}: {previewData.account_name} ({previewData.account_id})
                </div>
                <div className="text-muted-foreground">{t('date')}: {previewData.date}</div>
              </div>

              {previewData.will_create_positions.length > 0 && (
                <div className="text-sm">
                  <div className="font-medium text-green-600">{t('willCreate', { count: previewData.will_create_positions.length })}</div>
                  <ul className="list-disc list-inside text-muted-foreground">
                    {previewData.will_create_positions.map((pos, i) => (
                      <li key={i}>{pos.name}: {pos.value} {pos.currency}</li>
                    ))}
                  </ul>
                </div>
              )}

              {previewData.will_update_positions.length > 0 && (
                <div className="text-sm">
                  <div className="font-medium text-blue-600">{t('willUpdate', { count: previewData.will_update_positions.length })}</div>
                  <ul className="list-disc list-inside text-muted-foreground">
                    {previewData.will_update_positions.map((pos, i) => (
                      <li key={i}>{pos.name}: {pos.value} {pos.currency}</li>
                    ))}
                  </ul>
                </div>
              )}

              {previewData.will_delete_positions.length > 0 && (
                <div className="text-sm">
                  <div className="font-medium text-red-600">{t('willDelete', { count: previewData.will_delete_positions.length })}</div>
                  <ul className="list-disc list-inside text-muted-foreground">
                    {previewData.will_delete_positions.map((pos, i) => (
                      <li key={i}>{pos.name}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
          <DialogFooter>
            <Button variant="outline" onClick={() => { setShowConfirmDialog(false); setSyncingId(null); }}>
              {t('common:cancel')}
            </Button>
            <Button onClick={handleConfirmSync} disabled={syncSynchronizer.isPending}>
              {syncSynchronizer.isPending ? t('syncing') : t('confirmSyncButton')}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={showHistoryDialog} onOpenChange={setShowHistoryDialog}>
        <DialogContent className="max-h-[85vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>{t('syncHistory')}</DialogTitle>
          </DialogHeader>
          <div className="space-y-4">
            {historyData?.history && historyData.history.length > 0 ? (
              historyData.history.map((entry) => (
                <Card key={entry.id}>
                  <CardContent className="pt-4">
                    <div className="flex justify-between items-start mb-2">
                      <div className="text-sm font-medium">
                        {new Date(entry.synced_at).toLocaleString()}
                      </div>
                      <Badge variant={entry.created_count > 0 ? 'default' : 'secondary'}>
                        {t('createdCount', { count: entry.created_count })}
                      </Badge>
                    </div>
                    <div className="text-sm text-muted-foreground mb-2">
                      {t('common:account')}: {entry.account_name || entry.account_id || 'N/A'}
                    </div>
                    <div className="grid grid-cols-3 gap-2 text-xs text-muted-foreground mb-2">
                      <div>{t('created')}: {entry.created_count}</div>
                      <div>{t('updated')}: {entry.updated_count}</div>
                      <div>{t('deleted')}: {entry.deleted_count}</div>
                    </div>
                    {entry.positions_summary && entry.positions_summary.length > 0 && (
                      <div className="text-xs">
                        <div className="font-medium mb-1">{t('positions')}:</div>
                        <ul className="list-disc list-inside text-muted-foreground">
                          {entry.positions_summary.map((pos, i) => (
                            <li key={i}>{pos.name}: {pos.value.toLocaleString()} {pos.currency}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </CardContent>
                </Card>
              ))
            ) : (
              <div className="text-center text-muted-foreground py-4">
                {t('noSyncHistory')}
              </div>
            )}
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => setShowHistoryDialog(false)}>{t('common:close')}</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <Dialog open={deleteConfirmOpen} onOpenChange={setDeleteConfirmOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t('deleteSynchronizer')}</DialogTitle>
          </DialogHeader>
          <p className="text-sm text-muted-foreground">
            {t('confirmDeleteSynchronizer')}
          </p>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setDeleteConfirmOpen(false)}>{t('common:cancel')}</Button>
            <Button variant="destructive" onClick={confirmDelete}>{t('common:delete')}</Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
