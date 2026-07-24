import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './select';

interface CurrencySelectProps {
  value: string;
  onValueChange: (value: string) => void;
  currencies: string[];
  placeholder?: string;
  className?: string;
}

export function CurrencySelect({
  value,
  onValueChange,
  currencies,
  placeholder,
  className,
}: CurrencySelectProps) {
  return (
    <Select value={value} onValueChange={onValueChange}>
      <SelectTrigger className={className}>
        <SelectValue placeholder={placeholder} />
      </SelectTrigger>
      <SelectContent>
        {currencies.map((c) => (
          <SelectItem key={c} value={c}>
            {c}
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}