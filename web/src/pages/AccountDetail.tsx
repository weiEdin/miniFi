import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useParams, useNavigate } from 'react-router-dom';
import { useQueryClient } from '@tanstack/react-query';
import { Plus, Lock, Info, RefreshCw } from 'lucide-react';
import { useAccount } from '../hooks/useAccounts';
import { usePositions } from '../hooks/usePositions';
import { useSettings } from '../hooks/useSettings';
import { usePreviewSynchronizer, useSyncSynchronizer } from '../hooks/useSynchronizers';
import type { AccountData } from '../hooks/useAccounts';
import type { PositionData } from '../hooks/usePositions';
import type { SyncPreview } from '../hooks/useSynchronizers';
import { api } from '../lib/api';
import { DEFAULT_CURRENCIES, formatCurrency } from '../lib/currency';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '../components/ui/dialog';
import { Input } from '../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { CurrencySelect } from '../components/ui/currency-select';
import { Skeleton } from '../components/ui/skeleton';
import { EditAccountDialog } from '../components/assets/EditAccountDialog';

export function AccountDetail() {
  const { t } = useTranslation(['accounts', 'common']);
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data: account, isLoading: accountLoading } = useAccount(id!);
  const { data: positionsData, isLoading: positionsLoading } = usePositions(id!);
  const previewSynchronizer = usePreviewSynchronizer();
  const syncSynchronizer = useSyncSynchronizer();
  const { data: settings } = useSettings();

  const [editAccountDialogOpen, setEditAccountDialogOpen] = useState(false);
  const [detailDialogOpen, setDetailDialogOpen] = useState(false);
  const [addPositionOpen, setAddPositionOpen] = useState(false);
  const [deleteAccountOpen, setDeleteAccountOpen] = useState(false);
  const [deactivateOpen, setDeactivateOpen] = useState(false);
  const [memoDialogOpen, setMemoDialogOpen] = useState(false);
  const [selectedPosition, setSelectedPosition] = useState<PositionData | null>(null);
  const [memoValue, setMemoValue] = useState('');
  const [showSyncConfirmDialog, setShowSyncConfirmDialog] = useState(false);
  const [showSyncResultDialog, setShowSyncResultDialog] = useState(false);
  const [previewData, setPreviewData] = useState<SyncPreview | null>(null);
  const [syncResult, setSyncResult] = useState<any>(null);
  const [syncingId, setSyncingId] = useState<string | null>(null);

  const [posName, setPosName] = useState('');
  const [posType, setPosType] = useState('asset');
  const [posAssetType, setPosAssetType] = useState('cash');
  const [posLiabilityType, setPosLiabilityType] = useState('');
  const [posValue, setPosValue] = useState('');
  const [posCurrency, setPosCurrency] = useState('GBP');
  const [posInterestRate, setPosInterestRate] = useState('');

  if (accountLoading || positionsLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-32" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  const positions = positionsData?.positions || [];

  const handleEditAccount = async (accountId: string, data: Partial<AccountData>) => {
    await api.accounts.update(accountId, data);
    queryClient.invalidateQueries({ queryKey: ['account', id] });
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
  };

  const handleDeactivate = async () => {
    await api.accounts.deactivate(account!.id);
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
    setDeactivateOpen(false);
    navigate('/accounts');
  };

  const handleDeleteAccount = async () => {
    await api.accounts.delete(id!);
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
    navigate('/accounts');
  };

  const handleActivate = async () => {
    await api.accounts.activate(id!);
    queryClient.invalidateQueries({ queryKey: ['account', id] });
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
  };

  const handleAddPosition = async () => {
    if (!posName.trim()) return;
    await api.positions.create({
      account_id: id!,
      name: posName,
      type: posType,
      asset_type: posType === 'asset' ? posAssetType : null,
      liability_type: posType === 'liability' ? posLiabilityType : null,
      value: parseFloat(posValue) || 0,
      currency: posCurrency,
      interest_rate: posInterestRate ? parseFloat(posInterestRate) : null,
    });
    queryClient.invalidateQueries({ queryKey: ['positions', id] });
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
    setAddPositionOpen(false);
    setPosName('');
    setPosValue('');
    setPosInterestRate('');
  };

  const handleOpenMemo = (position: PositionData) => {
    setSelectedPosition(position);
    setMemoValue(position.memo || '');
    setMemoDialogOpen(true);
  };

  const handleSaveMemo = async () => {
    if (!selectedPosition) return;
    await api.positions.update(selectedPosition.id, { memo: memoValue });
    queryClient.invalidateQueries({ queryKey: ['positions', id] });
    setMemoDialogOpen(false);
  };

  const handleSync = async () => {
    if (!account?.synchronizer_id) return;
    setSyncingId(account.synchronizer_id);
    setSyncResult(null);
    setPreviewData(null);

    try {
      const response = await previewSynchronizer.mutateAsync(account.synchronizer_id) as { status: string; preview: SyncPreview };
      if (response.status === 'preview') {
        setPreviewData(response.preview);
        setShowSyncConfirmDialog(true);
      }
    } catch (error: any) {
      console.error('Preview failed:', error);
      const errorMessage = error?.detail || error?.message || 'Failed to fetch preview';
      setSyncResult({ status: 'error', errors: [errorMessage] });
      setShowSyncResultDialog(true);
    }
  };

  const handleConfirmSync = async () => {
    if (!syncingId) return;

    try {
      const result = await syncSynchronizer.mutateAsync(syncingId);
      setSyncResult(result);
      setShowSyncConfirmDialog(false);
      setPreviewData(null);
      setShowSyncResultDialog(true);
      queryClient.invalidateQueries({ queryKey: ['positions', id] });
      queryClient.invalidateQueries({ queryKey: ['accounts'] });
    } catch (error: any) {
      console.error('Sync failed:', error);
      const errorMessage = error?.detail || error?.message || 'Sync failed';
      setSyncResult({ status: 'error', errors: [errorMessage] });
      setShowSyncResultDialog(true);
    } finally {
      setSyncingId(null);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => navigate('/accounts')}>
          {t('common:back')}
        </Button>
        <h1 className="text-2xl font-bold flex items-center gap-2">
          {account?.name}
          {account?.is_active === false && (
            <Lock className="h-5 w-5 text-amber-500" />
          )}
        </h1>
      </div>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>{t('accountInfo')}</CardTitle>
          <div className="flex items-center gap-2">
            {account?.synchronizer_id && (
              <Button
                size="sm"
                onClick={handleSync}
                disabled={previewSynchronizer.isPending || syncSynchronizer.isPending}
              >
                <RefreshCw className={`mr-2 h-4 w-4 ${(previewSynchronizer.isPending || syncSynchronizer.isPending) ? 'animate-spin' : ''}`} />
                Sync Now
              </Button>
            )}
            {account?.detail && (
              <button
                onClick={() => setDetailDialogOpen(true)}
                className="flex items-center gap-1.5 text-sm text-muted-foreground hover:text-foreground transition-colors"
              >
                Detail
              </button>
            )}
          </div>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-muted-foreground">{t('common:accountType')}</p>
              <p>{account?.account_type ? t(account.account_type) : ''}</p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">{t('common:currency')}</p>
              <p>{account?.currency}</p>
            </div>
            {account?.institution && (
              <div>
                <p className="text-sm text-muted-foreground">{t('common:institution')}</p>
                <p>{account.institution}</p>
              </div>
            )}
            {account?.account_number && (
              <div>
                <p className="text-sm text-muted-foreground">{t('common:accountNumber')}</p>
                <p>{account.account_number}</p>
              </div>
            )}
            {account?.sort_code && (
              <div>
                <p className="text-sm text-muted-foreground">{t('common:sortCode')}</p>
                <p>{account.sort_code}</p>
              </div>
            )}
            <div>
              <p className="text-sm text-muted-foreground">{t('common:status')}</p>
              <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${
                account?.is_active === false
                  ? 'bg-zinc-100 text-zinc-600'
                  : 'bg-green-100 text-green-700'
              }`}>
                {account?.is_active === false ? t('common:inactive') : t('common:active')}
              </span>
            </div>
          </div>
          <div className="mt-4 pt-4 border-t">
            <p className="text-sm text-muted-foreground">{t('totalValue')}</p>
            <p className={`text-2xl font-bold ${
              (account?.balance ?? 0) < 0 ? 'text-red-600' : ''
            }`}>
              {formatCurrency(account?.balance ?? 0, account?.currency || 'USD')}
            </p>
          </div>
          <div className="flex gap-2 mt-4">
            {account?.is_active !== false ? (
              <>
                <Button variant="outline" onClick={() => setEditAccountDialogOpen(true)}>
                  {t('editAccount')}
                </Button>
                <Button variant="destructive" onClick={() => setDeactivateOpen(true)}>
                  {t('deactivate')}
                </Button>
              </>
            ) : (
              <>
                <Button variant="outline" onClick={handleActivate}>
                  {t('activate')}
                </Button>
                <Button variant="destructive" onClick={() => setDeleteAccountOpen(true)}>
                  {t('deleteAccount')}
                </Button>
              </>
            )}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>{t('positionsTitle')} ({positions.length})</CardTitle>
          {account?.is_active !== false && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => setAddPositionOpen(true)}
              className="flex items-center gap-1.5"
            >
              <Plus className="h-4 w-4" />
              {t('addPosition')}
            </Button>
          )}
        </CardHeader>
        <CardContent>
          {positions.length > 0 ? (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {positions.map((pos) => (
                <Card
                  key={pos.id}
                  className="cursor-pointer hover:shadow-md transition-shadow"
                  onClick={() => navigate(`/positions/${pos.id}`)}
                >
                  <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                    <CardTitle className="text-sm font-medium">{pos.name}</CardTitle>
                    <div className="flex items-center gap-1">
                      {pos.interest_rate != null && pos.interest_rate > 0 && (
                        <span className="text-xs px-1.5 py-0.5 rounded bg-blue-100 text-blue-700">
                          {pos.interest_rate}%
                        </span>
                      )}
                      <span className={`text-xs px-2 py-1 rounded ${
                        pos.type === 'liability' ? 'bg-red-100 text-red-700' : 'bg-green-100 text-green-700'
                      }`}>
                        {pos.type === 'liability' ? t('common:liability') : t('common:asset')}
                      </span>
                      <button
                        onClick={(e) => { e.stopPropagation(); handleOpenMemo(pos); }}
                        className="p-1 text-muted-foreground hover:text-foreground transition-colors"
                        title={t('viewMemo')}
                      >
                        <Info className="h-4 w-4" />
                      </button>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <div className="text-2xl font-bold">
                      {formatCurrency(pos.value, pos.currency || 'USD')}
                    </div>
                    <p className="text-xs text-muted-foreground mt-1">
                      {pos.type === 'liability' ? pos.liability_type : pos.asset_type}
                    </p>
                  </CardContent>
                </Card>
              ))}
            </div>
          ) : (
            <p className="text-center text-muted-foreground py-4">{t('noPositionsYet')}</p>
          )}
        </CardContent>
      </Card>

      <EditAccountDialog
        open={editAccountDialogOpen}
        onOpenChange={setEditAccountDialogOpen}
        account={account || null}
        onSave={handleEditAccount}
      />

      <Dialog open={addPositionOpen} onOpenChange={setAddPositionOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t('addPosition')}</DialogTitle>
          </DialogHeader>
          <div className="space-y-4 py-2">
            <div className="space-y-2">
              <label className="text-sm font-medium">{t('common:name')}</label>
              <Input
                placeholder="e.g., Main Savings"
                value={posName}
                onChange={(e) => setPosName(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">{t('common:type')}</label>
              <Select value={posType} onValueChange={setPosType}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="asset">{t('common:asset')}</SelectItem>
                  <SelectItem value="liability">{t('common:liability')}</SelectItem>
                </SelectContent>
              </Select>
            </div>
            {posType === 'asset' && (
              <div className="space-y-2">
                <label className="text-sm font-medium">{t('common:assetType')}</label>
                <Select value={posAssetType} onValueChange={setPosAssetType}>
                  <SelectTrigger>
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="cash">{t('common:cash')}</SelectItem>
                    <SelectItem value="equity">{t('common:equity')}</SelectItem>
                    <SelectItem value="fixed_income">{t('common:fixedIncome')}</SelectItem>
                    <SelectItem value="real_estate">{t('common:realEstate')}</SelectItem>
                    <SelectItem value="pension">{t('common:pension')}</SelectItem>
                    <SelectItem value="commodity">{t('common:commodity')}</SelectItem>
                    <SelectItem value="alternative">{t('common:alternative')}</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            )}
            {posType === 'liability' && (
              <div className="space-y-2">
                <label className="text-sm font-medium">{t('common:liabilityType')}</label>
                <Select value={posLiabilityType} onValueChange={setPosLiabilityType}>
                  <SelectTrigger>
                    <SelectValue placeholder={t("common:selectType")} />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="credit_card">{t('common:creditCard')}</SelectItem>
                    <SelectItem value="mortgage">{t('common:mortgage')}</SelectItem>
                    <SelectItem value="loan">{t('common:loan')}</SelectItem>
                  </SelectContent>
                </Select>
              </div>
            )}
            <div className="space-y-2">
              <label className="text-sm font-medium">{t('common:value')}</label>
              <Input
                type="number"
                min="0"
                placeholder="0.00"
                value={posValue}
                onChange={(e) => setPosValue(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">{t('common:currency')}</label>
              <CurrencySelect
                value={posCurrency}
                onValueChange={setPosCurrency}
                currencies={settings?.supported_currencies ?? DEFAULT_CURRENCIES}
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">{t('common:interestRatePercent')} <span className="text-muted-foreground font-normal">{t('common:optional')}</span></label>
              <Input
                type="number"
                min="0"
                max="100"
                step="0.01"
                placeholder="e.g., 5.5"
                value={posInterestRate}
                onChange={(e) => setPosInterestRate(e.target.value)}
              />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setAddPositionOpen(false)}>{t('common:cancel')}</Button>
            <Button onClick={handleAddPosition} disabled={!posName.trim()}>{t('common:add')}</Button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={detailDialogOpen} onOpenChange={setDetailDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t('accountDetail')}</DialogTitle>
          </DialogHeader>
          <div className="py-2">
            <p className="text-sm leading-relaxed text-muted-foreground whitespace-pre-wrap">
              {account?.detail || t('noDetailsProvided')}
            </p>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={deleteAccountOpen} onOpenChange={setDeleteAccountOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t('deleteAccount')}</DialogTitle>
          </DialogHeader>
          <div className="space-y-3">
            <p className="text-sm text-muted-foreground">
              {t('areYouSureDelete')} <span className="font-medium text-foreground">{account?.name}</span>?
            </p>
            <div className="rounded-md bg-red-50 p-3 text-sm text-red-700">
              <p className="font-medium">{t('warningDelete')}</p>
              <ul className="mt-1 list-disc list-inside">
                <li>{t('accountInformation')}</li>
                <li>{t('allPositions')} ({positions.length} positions)</li>
              </ul>
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setDeleteAccountOpen(false)}>{t('common:cancel')}</Button>
            <Button variant="destructive" onClick={handleDeleteAccount}>{t('deleteAccount')}</Button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={deactivateOpen} onOpenChange={setDeactivateOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t('deactivateAccount')}</DialogTitle>
          </DialogHeader>
          <p className="text-sm text-muted-foreground">
            {t('warningDeactivate')} <span className="font-medium text-foreground">{account?.name}</span>?
          </p>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setDeactivateOpen(false)}>{t('common:cancel')}</Button>
            <Button variant="destructive" onClick={handleDeactivate}>{t('deactivate')}</Button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={memoDialogOpen} onOpenChange={setMemoDialogOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t('common:memo')} — {selectedPosition?.name}</DialogTitle>
          </DialogHeader>
          <div className="py-2">
            <textarea
              className="w-full min-h-[120px] rounded-md border border-input bg-background px-3 py-2 text-sm placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
              placeholder={t('enterMemo')}
              value={memoValue}
              onChange={(e) => setMemoValue(e.target.value)}
            />
          </div>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setMemoDialogOpen(false)}>{t('common:cancel')}</Button>
            <Button onClick={handleSaveMemo}>{t('common:save')}</Button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={showSyncConfirmDialog} onOpenChange={setShowSyncConfirmDialog}>
        <DialogContent className="max-h-[85vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>{t('common:confirmSync')}</DialogTitle>
          </DialogHeader>
          {previewData && (
            <div className="space-y-4">
              <div className="text-sm">
                <div className="font-medium">{t('confirmSyncAccount')}</div>
                <div className="text-muted-foreground">
                  {previewData.account_exists ? t('confirmSyncUpdate') : t('confirmSyncCreate')}: {previewData.account_name} ({previewData.account_id})
                </div>
                <div className="text-muted-foreground">{t('confirmSyncDate')} {previewData.date}</div>
              </div>

              {previewData.will_create_positions.length > 0 && (
                <div className="text-sm">
                  <div className="font-medium text-green-600">{t('confirmSyncWillCreate')} ({previewData.will_create_positions.length})</div>
                  <ul className="list-disc list-inside text-muted-foreground">
                    {previewData.will_create_positions.map((pos, i) => (
                      <li key={i}>{pos.name}: {pos.value} {pos.currency}</li>
                    ))}
                  </ul>
                </div>
              )}

              {previewData.will_update_positions.length > 0 && (
                <div className="text-sm">
                  <div className="font-medium text-blue-600">{t('confirmSyncWillUpdate')} ({previewData.will_update_positions.length})</div>
                  <ul className="list-disc list-inside text-muted-foreground">
                    {previewData.will_update_positions.map((pos, i) => (
                      <li key={i}>{pos.name}: {pos.value} {pos.currency}</li>
                    ))}
                  </ul>
                </div>
              )}

              {previewData.will_delete_positions.length > 0 && (
                <div className="text-sm">
                  <div className="font-medium text-red-600">{t('confirmSyncWillDelete')} ({previewData.will_delete_positions.length})</div>
                  <ul className="list-disc list-inside text-muted-foreground">
                    {previewData.will_delete_positions.map((pos, i) => (
                      <li key={i}>{pos.name}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          )}
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => { setShowSyncConfirmDialog(false); setSyncingId(null); }}>
              {t('common:cancel')}
            </Button>
            <Button onClick={handleConfirmSync} disabled={syncSynchronizer.isPending}>
              {syncSynchronizer.isPending ? t('common:syncing') : t('common:confirmSync')}
            </Button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={showSyncResultDialog} onOpenChange={setShowSyncResultDialog}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t('syncResult')}</DialogTitle>
          </DialogHeader>
          {syncResult && (
            <div className="space-y-4">
              <div className={`grid grid-cols-3 gap-4 text-sm ${syncResult.status === 'error' ? 'text-destructive' : ''}`}>
                <div>
                  <span className="text-muted-foreground">{t('common:created')}</span> {syncResult.created || 0}
                </div>
                <div>
                  <span className="text-muted-foreground">{t('common:updated')}</span> {syncResult.updated || 0}
                </div>
                <div>
                  <span className="text-muted-foreground">{t('common:deleted')}</span> {syncResult.deleted || 0}
                </div>
              </div>
              {syncResult.errors && syncResult.errors.length > 0 && (
                <div className="text-destructive text-sm">
                  {syncResult.errors.map((error: string, i: number) => (
                    <div key={i}>{error}</div>
                  ))}
                </div>
              )}
            </div>
          )}
          <div className="flex justify-end gap-2 pt-4">
            <Button onClick={() => { setShowSyncResultDialog(false); setSyncResult(null); }}>
              {t('common:close')}
            </Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
