import { create } from 'zustand';

interface DisplayCurrencyState {
  displayCurrency: string | null;
  setDisplayCurrency: (currency: string) => void;
}

export const useDisplayCurrencyStore = create<DisplayCurrencyState>((set) => ({
  displayCurrency: null,
  setDisplayCurrency: (currency) => set({ displayCurrency: currency }),
}));

export const DEFAULT_CURRENCIES: string[] = Object.freeze(['CNY', 'USD', 'GBP', 'EUR', 'JPY', 'HKD']) as string[];

const CURRENCY_SYMBOLS: Record<string, string> = {
  CNY: '¥',
  USD: '$',
  GBP: '£',
  EUR: '€',
  JPY: '¥',
  HKD: 'HK$',
};

export function formatCurrency(value: number, currency: string) {
  const symbol = CURRENCY_SYMBOLS[currency] || currency;
  const formatted = value.toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
  return (
    <>
      <span className="text-xs text-muted-foreground">{currency}</span>{' '}
      <span>{symbol}{formatted}</span>
    </>
  );
}

export function getConversionRate(
  rates: Record<string, Record<string, number>> | undefined,
  from: string,
  to: string,
): number {
  if (!rates || from === to) return 1;
  if (rates[from]?.[to] !== undefined) return rates[from][to];
  if (rates[to]?.[from] !== undefined) return 1 / rates[to][from];
  return 1;
}