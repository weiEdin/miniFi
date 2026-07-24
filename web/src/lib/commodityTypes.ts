export interface CommodityType {
  name: string;
  unit: string;
  current_price: number;
  currency: string;
  description: string;
}

export interface CommodityTypesConfig {
  commodities: Record<string, CommodityType>;
}