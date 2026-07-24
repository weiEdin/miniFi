import { useState, useEffect } from 'react';
import { useTranslation } from 'react-i18next';
import { useQueryClient, useMutation, useQuery } from '@tanstack/react-query';
import { api } from '../../lib/api';
import type { LatestRatesResponse, SyncRatesResponse } from '../../lib/api';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { Label } from '../ui/label';
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from '../ui/select';
import { CurrencySelect } from '../ui/currency-select';
import type { Settings } from '../../hooks/useSettings';

interface SettingsFormProps {
  settings: Settings;
  onSave: (data: Settings) => void;
  isSaving: boolean;
}

export function SettingsForm({ settings, onSave, isSaving }: SettingsFormProps) {
  const { t, i18n } = useTranslation('settings');
  const [formData, setFormData] = useState<Settings>(settings);
  const [preferredLanguage, setPreferredLanguage] = useState(
    localStorage.getItem('preferred_language') || 'en'
  );
  const queryClient = useQueryClient();

  useEffect(() => {
    setFormData(settings);
  }, [settings]);

  const { data: latestRates } = useQuery<LatestRatesResponse>({
    queryKey: ['fx-rates', 'latest'],
    queryFn: () => api.fxRates.getLatest(),
  });

  const syncMutation = useMutation<SyncRatesResponse, Error, void>({
    mutationFn: () => api.fxRates.sync(formData.base_currency),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['fx-rates'] });
    },
  });

  const updateWeight = (key: keyof Settings['health_score']['weights'], value: number) => {
    setFormData({
      ...formData,
      health_score: {
        ...formData.health_score,
        weights: {
          ...formData.health_score.weights,
          [key]: value,
        },
      },
    });
  };

  const updateStatusWeight = (key: keyof Settings['health_score']['status_weights'], value: number) => {
    setFormData({
      ...formData,
      health_score: {
        ...formData.health_score,
        status_weights: {
          ...formData.health_score.status_weights,
          [key]: value,
        },
      },
    });
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h2 className="text-lg font-semibold">{t('systemConfig')}</h2>
        <Button onClick={() => onSave(formData)} disabled={isSaving}>
          {isSaving ? t('saving') : t('saveChanges')}
        </Button>
      </div>

      <Card>
        <CardHeader>
          <CardTitle>{t('language')}</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            <Label>{t('displayLanguage')}</Label>
            <Select
              value={preferredLanguage}
              onValueChange={(value) => {
                setPreferredLanguage(value);
                localStorage.setItem('preferred_language', value);
                i18n.changeLanguage(value);
              }}
            >
              <SelectTrigger className="w-48">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="en">English</SelectItem>
                <SelectItem value="zh">中文</SelectItem>
              </SelectContent>
            </Select>
            <p className="text-sm text-muted-foreground">
              {t('languageDescription')}
            </p>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>{t('exchangeRate')}</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label>{t('baseCurrency')}</Label>
              <CurrencySelect
                value={formData.base_currency}
                onValueChange={(value) => setFormData({ ...formData, base_currency: value })}
                currencies={formData.supported_currencies}
                className="w-48"
              />
            </div>
            
            <div className="space-y-2">
              <Label>{t('provider')}</Label>
              <Select
                value={formData.fx_provider}
                onValueChange={(value) => setFormData({ ...formData, fx_provider: value })}
              >
                <SelectTrigger className="w-48">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="frankfurter">{t('frankfurterECB')}</SelectItem>
                </SelectContent>
              </Select>
              <p className="text-sm text-muted-foreground">
                {t('frankfurterDescription')}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-4 pt-2">
            <Button
              onClick={() => syncMutation.mutate()}
              disabled={syncMutation.isPending}
            >
              {syncMutation.isPending ? t('syncing') : t('syncToday')}
            </Button>
            
            {latestRates?.date && (
              <span className="text-sm text-muted-foreground">
                {t('lastSynced')}: {latestRates.date}
              </span>
            )}
            
            {syncMutation.isSuccess && (
              <span className="text-sm text-green-600">
                {t('syncedCount', { count: syncMutation.data?.rates_count })}
              </span>
            )}
            
            {syncMutation.isError && (
              <span className="text-sm text-red-600">
                {t('failedToSync')}
              </span>
            )}
          </div>

          {latestRates?.date && latestRates.rates && Object.keys(latestRates.rates).length > 0 && (
            <div className="pt-4 border-t">
              <Label className="text-sm font-medium">{t('currentRates', { date: latestRates.date })}</Label>
              {latestRates.rates[formData.base_currency] ? (
                <div className="flex flex-wrap gap-3 mt-2">
                  <div className="flex items-center gap-1 text-sm">
                    <span className="font-mono font-medium">{formData.base_currency}</span>
                    <span className="text-muted-foreground">1.0000</span>
                  </div>
                  {Object.entries(latestRates.rates[formData.base_currency]).map(([currency, rate]) => (
                    <div key={currency} className="flex items-center gap-1 text-sm">
                      <span className="font-mono font-medium">{currency}</span>
                      <span className="text-muted-foreground">{rate.toFixed(4)}</span>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="text-sm text-muted-foreground mt-2">
                  {t('noRatesForBase', { currency: formData.base_currency })}
                </p>
              )}
            </div>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>{t('healthScoreWeights')}</CardTitle>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="grid grid-cols-2 gap-4">
            {Object.entries(formData.health_score.weights).map(([key, value]) => (
              <div key={key} className="space-y-2">
                <Label className="capitalize">{key}</Label>
                <div className="flex items-center gap-2">
                  <Input
                    type="number"
                    step="0.05"
                    min="0"
                    max="1"
                    className="w-24"
                    value={value}
                    onChange={(e) => updateWeight(key as keyof Settings['health_score']['weights'], parseFloat(e.target.value))}
                  />
                  <span className="text-sm text-muted-foreground">
                    {Math.round(value * 100)}%
                  </span>
                </div>
              </div>
            ))}
          </div>

          <div className="border-t pt-4">
            <h4 className="font-medium mb-4">{t('statusThresholds')}</h4>
            <div className="grid grid-cols-3 gap-4">
              {Object.entries(formData.health_score.status_weights).map(([key, value]) => (
                <div key={key} className="space-y-2">
                  <Label className="capitalize">{key}</Label>
                  <Input
                    type="number"
                    min="0"
                    max="100"
                    className="w-24"
                    value={value}
                    onChange={(e) => updateStatusWeight(key as keyof Settings['health_score']['status_weights'], parseInt(e.target.value))}
                  />
                </div>
              ))}
            </div>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>{t('transferMatching')}</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <div>
              <Label>{t('enableTransferMatching')}</Label>
              <p className="text-sm text-muted-foreground">
                {t('transferMatchingDescription')}
              </p>
            </div>
            <Button
              variant={formData.transfer_matching.enabled ? "default" : "outline"}
              size="sm"
              onClick={() =>
                setFormData({
                  ...formData,
                  transfer_matching: { ...formData.transfer_matching, enabled: !formData.transfer_matching.enabled },
                })
              }
            >
              {formData.transfer_matching.enabled ? t('enabled') : t('disabled')}
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
