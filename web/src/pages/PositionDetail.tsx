import { useState } from 'react';
import { useTranslation } from 'react-i18next';
import { useParams, useNavigate } from 'react-router-dom';
import { useQueryClient } from '@tanstack/react-query';
import { Plus, Trash2, Lock } from 'lucide-react';
import { usePosition, usePositionHistory } from '../hooks/usePositions';
import { useAccount } from '../hooks/useAccounts';
import { useSettings } from '../hooks/useSettings';
import { api } from '../lib/api';
import { DEFAULT_CURRENCIES, formatCurrency } from '../lib/currency';
import { Button } from '../components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '../components/ui/dialog';
import { Input } from '../components/ui/input';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { CurrencySelect } from '../components/ui/currency-select';
import { Skeleton } from '../components/ui/skeleton';

export function PositionDetail() {
  const { t } = useTranslation(['accounts', 'common']);
  const { t: tCommon } = useTranslation('common');
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();

  const { data: position, isLoading: positionLoading } = usePosition(id!);
  const { data: historyData, isLoading: historyLoading } = usePositionHistory(id!, 30);
  const { data: account } = useAccount(position?.account_id || '');
  const { data: settings } = useSettings();

  const isReadonly = account?.is_active === false;

  const [addHistoryOpen, setAddHistoryOpen] = useState(false);
  const [historyDate, setHistoryDate] = useState(new Date().toISOString().split('T')[0]);
  const [historyValue, setHistoryValue] = useState('');
  const [deleteConfirmOpen, setDeleteConfirmOpen] = useState(false);
  const [deleteTargetDate, setDeleteTargetDate] = useState('');
  const [deletePositionOpen, setDeletePositionOpen] = useState(false);
  const [editOpen, setEditOpen] = useState(false);
  const [editName, setEditName] = useState('');
  const [editType, setEditType] = useState('asset');
  const [editAssetType, setEditAssetType] = useState('');
  const [editLiabilityType, setEditLiabilityType] = useState('');
  const [editCurrency, setEditCurrency] = useState('GBP');
  const [editInterestRate, setEditInterestRate] = useState('');
  const [editMemo, setEditMemo] = useState('');

  if (positionLoading || historyLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-32" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  const history = historyData?.history || [];

  const handleAddHistory = async () => {
    if (!historyDate || !historyValue) return;
    await api.positions.addHistory(id!, historyDate, parseFloat(historyValue));
    queryClient.invalidateQueries({ queryKey: ['position-history', id] });
    queryClient.invalidateQueries({ queryKey: ['position', id] });
    setAddHistoryOpen(false);
    setHistoryValue('');
  };

  const handleDeleteHistory = async () => {
    await api.positions.deleteHistory(id!, deleteTargetDate);
    queryClient.invalidateQueries({ queryKey: ['position-history', id] });
    queryClient.invalidateQueries({ queryKey: ['position', id] });
    setDeleteConfirmOpen(false);
    setDeleteTargetDate('');
  };

  const handleDeletePosition = async () => {
    await api.positions.delete(id!);
    queryClient.invalidateQueries({ queryKey: ['positions', position?.account_id] });
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
    navigate(`/accounts/${position?.account_id}`);
  };

  const handleOpenEdit = () => {
    setEditName(position?.name || '');
    setEditType(position?.type || 'asset');
    setEditAssetType(position?.asset_type || 'cash');
    setEditLiabilityType(position?.liability_type || '');
    setEditCurrency(position?.currency || 'GBP');
    setEditInterestRate(position?.interest_rate != null ? String(position.interest_rate) : '');
    setEditMemo(position?.memo || '');
    setEditOpen(true);
  };

  const handleSaveEdit = async () => {
    await api.positions.update(id!, {
      name: editName,
      type: editType,
      asset_type: editType === 'asset' ? editAssetType : null,
      liability_type: editType === 'liability' ? editLiabilityType : null,
      currency: editCurrency,
      interest_rate: editInterestRate ? parseFloat(editInterestRate) : null,
      memo: editMemo,
    });
    queryClient.invalidateQueries({ queryKey: ['position', id] });
    queryClient.invalidateQueries({ queryKey: ['positions', position?.account_id] });
    queryClient.invalidateQueries({ queryKey: ['accounts'] });
    setEditOpen(false);
  };

  const LIABILITY_TYPE_TRANSLATIONS: Record<string, string> = {
    credit_card: 'creditCard',
    mortgage: 'mortgage',
    loan: 'loan',
  };

  const ASSET_TYPE_TRANSLATIONS: Record<string, string> = {
    cash: 'cash',
    equity: 'equity',
    fixed_income: 'fixedIncome',
    real_estate: 'realEstate',
    pension: 'pension',
    commodity: 'commodity',
    alternative: 'alternative',
  };

  const typeLabel = position?.type === 'liability'
    ? (position?.liability_type ? (LIABILITY_TYPE_TRANSLATIONS[position.liability_type] ? tCommon(LIABILITY_TYPE_TRANSLATIONS[position.liability_type]) : position.liability_type) : t('common:liability'))
    : (position?.asset_type ? (ASSET_TYPE_TRANSLATIONS[position.asset_type] ? tCommon(ASSET_TYPE_TRANSLATIONS[position.asset_type]) : position.asset_type) : t('common:asset'));

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-4">
        <Button variant="ghost" onClick={() => navigate(`/accounts/${position?.account_id}`)}>
          {t('common:back')}
        </Button>
        <h1 className="text-2xl font-bold flex items-center gap-2">
          {position?.name}
          {isReadonly && (
            <Lock className="h-5 w-5 text-amber-500" />
          )}
        </h1>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>{t('positionInfo')}</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-muted-foreground">{t('currentValue')}</p>
              <p className="text-2xl font-bold">
                {formatCurrency(position?.value || 0, position?.currency || 'USD')}
              </p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">{t('common:type')}</p>
              <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${
                position?.type === 'liability'
                  ? 'bg-red-100 text-red-700'
                  : 'bg-green-100 text-green-700'
              }`}>
                {position?.type === 'liability' ? t('common:liability') : t('common:asset')}
              </span>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">{position?.type === 'liability' ? t('common:liabilityType') : t('common:assetType')}</p>
              <p>{typeLabel}</p>
            </div>
            <div>
              <p className="text-sm text-muted-foreground">{t('common:currency')}</p>
              <p>{position?.currency}</p>
            </div>
            {position?.interest_rate != null && position.interest_rate > 0 && (
              <div>
                <p className="text-sm text-muted-foreground">{t('common:interestRate')}</p>
                <p className="text-blue-600 font-medium">{position.interest_rate}%</p>
              </div>
            )}
            {position?.updated_at && (
              <div>
                <p className="text-sm text-muted-foreground">{t('lastUpdated')}</p>
                <p>{new Date(position.updated_at).toLocaleDateString()}</p>
              </div>
            )}
            {account && (
              <div>
                <p className="text-sm text-muted-foreground">{t('confirmSyncAccount')}</p>
                <Button
                  variant="link"
                  className="p-0 h-auto text-sm"
                  onClick={() => navigate(`/accounts/${position?.account_id}`)}
                >
                  {account.name} ({account.account_type ? t(account.account_type) : account.account_type})
                </Button>
              </div>
            )}
          </div>
          {position?.memo && (
            <div className="mt-4 pt-4 border-t">
              <p className="text-sm text-muted-foreground">{t('common:memo')}</p>
              <p className="text-sm whitespace-pre-wrap">{position.memo}</p>
            </div>
          )}
          {!isReadonly && (
            <div className="flex gap-2 mt-4 pt-4 border-t">
              <Button variant="outline" onClick={handleOpenEdit}>{t('editPosition')}</Button>
              <Button variant="destructive" onClick={() => setDeletePositionOpen(true)}>{t('deletePosition')}</Button>
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>{t('valueHistoryDays')}</CardTitle>
          {!isReadonly && (
            <Button
              variant="outline"
              size="sm"
              onClick={() => setAddHistoryOpen(true)}
              className="flex items-center gap-1.5"
            >
              <Plus className="h-4 w-4" />
              {t('updateValue')}
            </Button>
          )}
        </CardHeader>
        <CardContent>
          {history.length > 0 ? (
            <div className="space-y-2">
              {history.map((entry, index) => (
                <div key={index} className="flex justify-between items-center p-2 border rounded">
                  <span className="text-sm text-muted-foreground">{entry.date}</span>
                  <div className="flex items-center gap-3">
                    <span className="font-medium">
                      {formatCurrency(entry.value, position?.currency || 'USD')}
                    </span>
                    {!isReadonly && (
                      <button
                        onClick={() => {
                          setDeleteTargetDate(entry.date);
                          setDeleteConfirmOpen(true);
                        }}
                        className="p-1 text-muted-foreground hover:text-red-500 transition-colors"
                        title={t("deleteEntry")}
                      >
                        <Trash2 className="h-4 w-4" />
                      </button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-center text-muted-foreground py-4">{t('noHistoryYet')}</p>
          )}
        </CardContent>
      </Card>

      <Dialog open={addHistoryOpen} onOpenChange={setAddHistoryOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t('updateValue')}</DialogTitle>
          </DialogHeader>
          <div className="space-y-4 py-2">
            <div className="space-y-2">
              <label className="text-sm font-medium">{t('common:date')}</label>
              <Input
                type="date"
                value={historyDate}
                max={new Date().toISOString().split('T')[0]}
                onChange={(e) => setHistoryDate(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">{t('common:value')}</label>
              <div className="flex items-center gap-2">
                <span className="text-lg font-medium text-muted-foreground">−</span>
                <Input
                  type="number"
                  min="0"
                  placeholder="0.00"
                  value={historyValue}
                  onChange={(e) => setHistoryValue(e.target.value)}
                />
              </div>
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setAddHistoryOpen(false)}>{t('common:cancel')}</Button>
            <Button onClick={handleAddHistory} disabled={!historyDate || !historyValue}>{t('common:add')}</Button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={deleteConfirmOpen} onOpenChange={setDeleteConfirmOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t('deleteHistoryEntry')}</DialogTitle>
          </DialogHeader>
          <p className="text-sm text-muted-foreground">
            {t('areYouSureDeleteEntryFor')} <span className="font-medium text-foreground">{deleteTargetDate}</span>?
          </p>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setDeleteConfirmOpen(false)}>{t('common:cancel')}</Button>
            <Button variant="destructive" onClick={handleDeleteHistory}>{t('common:delete')}</Button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={deletePositionOpen} onOpenChange={setDeletePositionOpen}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle>{t('deletePosition')}</DialogTitle>
          </DialogHeader>
          <p className="text-sm text-muted-foreground">
            {t('areYouSureDeletePosition')} <span className="font-medium text-foreground">{position?.name}</span>? {t('thisWillAlsoDeleteAllHistoryEntries')} ({history.length} entries).
          </p>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setDeletePositionOpen(false)}>{t('common:cancel')}</Button>
            <Button variant="destructive" onClick={handleDeletePosition}>{t('common:delete')}</Button>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={editOpen} onOpenChange={setEditOpen}>
        <DialogContent className="max-h-[85vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>{t('editPosition')}</DialogTitle>
          </DialogHeader>
          <div className="space-y-4 py-2">
            <div className="space-y-2">
              <label className="text-sm font-medium">{t('common:name')}</label>
              <Input value={editName} onChange={(e) => setEditName(e.target.value)} />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">{t('common:type')}</label>
              <Select value={editType} onValueChange={setEditType}>
                <SelectTrigger>
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="asset">{t('common:asset')}</SelectItem>
                  <SelectItem value="liability">{t('common:liability')}</SelectItem>
                </SelectContent>
              </Select>
            </div>
            {editType === 'asset' && (
              <div className="space-y-2">
                <label className="text-sm font-medium">{t('common:assetType')}</label>
                <Select value={editAssetType} onValueChange={setEditAssetType}>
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
            {editType === 'liability' && (
              <div className="space-y-2">
                <label className="text-sm font-medium">{t('common:liabilityType')}</label>
                <Select value={editLiabilityType} onValueChange={setEditLiabilityType}>
                  <SelectTrigger>
                    <SelectValue placeholder="Select type" />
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
              <label className="text-sm font-medium">{t('common:currency')}</label>
              <CurrencySelect
                value={editCurrency}
                onValueChange={setEditCurrency}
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
                value={editInterestRate}
                onChange={(e) => setEditInterestRate(e.target.value)}
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">{t('common:memo')} <span className="text-muted-foreground font-normal">{t('common:optional')}</span></label>
              <textarea
                className="w-full min-h-[80px] rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
                placeholder={t("notesAboutPosition")}
                value={editMemo}
                onChange={(e) => setEditMemo(e.target.value)}
              />
            </div>
          </div>
          <div className="flex justify-end gap-2 pt-4">
            <Button variant="outline" onClick={() => setEditOpen(false)}>{t('common:cancel')}</Button>
            <Button onClick={handleSaveEdit} disabled={!editName.trim()}>{t('common:save')}</Button>
          </div>
        </DialogContent>
      </Dialog>
    </div>
  );
}
