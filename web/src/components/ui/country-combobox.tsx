import { useMemo, useState } from 'react';
import { useTranslation } from 'react-i18next';
import { Command, CommandInput, CommandList, CommandEmpty, CommandItem } from 'cmdk';
import countries from 'i18n-iso-countries';
import enLocale from 'i18n-iso-countries/langs/en.json';
import zhLocale from 'i18n-iso-countries/langs/zh.json';
import { Check, ChevronDown } from 'lucide-react';
import { cn } from '@/lib/utils';
import { Button } from './button';
import { Popover, PopoverContent, PopoverTrigger } from './popover';

countries.registerLocale(enLocale);
countries.registerLocale(zhLocale);

interface CountryComboboxProps {
  value: string;
  onValueChange: (code: string) => void;
  placeholder?: string;
  className?: string;
}

export function CountryCombobox({ value, onValueChange, placeholder, className }: CountryComboboxProps) {
  const { t, i18n } = useTranslation('common');
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState('');

  const locale = i18n.language.startsWith('zh') ? 'zh' : 'en';

  const allCountries = useMemo<{ code: string; name: string }[]>(() => {
    const names = countries.getNames(locale, { select: 'official' }) as Record<string, string>;
    return Object.entries(names).map(([code, name]) => ({ code, name }));
  }, [locale]);

  const { name: selectedName, isKnown } = useMemo(() => {
    if (!value) return { name: '', isKnown: false };
    const name = countries.getName(value, locale);
    return name ? { name, isKnown: true } : { name: value, isKnown: false };
  }, [value, locale]);

  return (
    <Popover open={open} onOpenChange={setOpen}>
      <PopoverTrigger asChild>
        <Button
          type="button"
          variant="outline"
          role="combobox"
          aria-expanded={open}
          aria-haspopup="listbox"
          aria-controls="country-combobox-listbox"
          className={cn('w-full justify-between font-normal', className)}
        >
          <span
            className={cn(
              !selectedName && 'text-muted-foreground',
              selectedName && !isKnown && 'text-muted-foreground italic',
            )}
          >
            {selectedName || (placeholder ?? t('selectCountry'))}
          </span>
          <ChevronDown className="ml-2 h-4 w-4 opacity-50" />
        </Button>
      </PopoverTrigger>
      <PopoverContent className="w-full p-0">
        <Command shouldFilter={true} loop>
          <CommandInput
            placeholder={t('searchCountry')}
            value={query}
            onValueChange={setQuery}
            className="h-9"
          />
          <CommandList id="country-combobox-listbox" className="max-h-[260px] overflow-y-auto p-1">
            <CommandEmpty>{t('noCountryFound')}</CommandEmpty>
            {allCountries.map((c) => (
              <CommandItem
                key={c.code}
                value={`${c.name} ${c.code}`}
                onSelect={() => {
                  onValueChange(c.code);
                  setOpen(false);
                  setQuery('');
                }}
                className="flex items-center justify-between rounded-sm px-2 py-1.5 text-sm aria-selected:bg-zinc-100 dark:aria-selected:bg-zinc-800"
              >
                <span>{c.name}</span>
                <span className="flex items-center gap-2">
                  <span className="text-xs text-muted-foreground">{c.code}</span>
                  {value === c.code && <Check className="h-3.5 w-3.5" />}
                </span>
              </CommandItem>
            ))}
          </CommandList>
        </Command>
      </PopoverContent>
    </Popover>
  );
}
