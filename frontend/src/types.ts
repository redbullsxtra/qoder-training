export type Role = "admin" | "store_manager";

export interface User {
  id: number;
  username: string;
  full_name: string;
  role: Role;
  store_id: number | null;
  is_active: boolean;
}

export interface Product {
  id: number;
  sku: string;
  name: string;
  category: string;
  unit: string;
  price_thb: number;
  shelf_life_days: number;
  storage_type: string;
  description: string;
  is_active: boolean;
  created_at: string;
}

export interface Store {
  id: number;
  code: string;
  name: string;
  province: string;
  region: string;
  address: string;
  manager_name: string;
  phone: string;
  opened_date: string | null;
  is_active: boolean;
}

export interface Batch {
  id: number;
  batch_code: string;
  product_id: number;
  store_id: number;
  quantity: number;
  unit_cost_thb: number;
  manufacture_date: string;
  expiry_date: string;
  received_date: string;
  status: string;
  notes: string;
  created_at: string;
  updated_at: string;
  product: Product;
  store: Store;
}

export interface BatchPage {
  items: Batch[];
  total: number;
  page: number;
  page_size: number;
}

export interface DashboardSummary {
  total_products: number;
  total_stores: number;
  total_batches: number;
  total_units: number;
  total_inventory_value_thb: number;
  batches_by_category: Record<string, number>;
  units_by_category: Record<string, number>;
  batches_by_store: {
    store_id: number;
    code: string;
    name: string;
    province: string;
    batch_count: number;
    total_units: number;
  }[];
  recent_batches: Batch[];
}

export const CATEGORIES = [
  "fresh_chicken",
  "fresh_pork",
  "seafood",
  "frozen_food",
  "processed_food",
] as const;

export const CATEGORY_LABELS: Record<string, string> = {
  fresh_chicken: "Fresh Chicken",
  fresh_pork: "Fresh Pork",
  seafood: "Seafood",
  frozen_food: "Frozen Food",
  processed_food: "Processed Food",
};

export const STATUSES = ["in_stock", "sold_out", "withdrawn"] as const;

export const STATUS_LABELS: Record<string, string> = {
  in_stock: "In Stock",
  sold_out: "Sold Out",
  withdrawn: "Withdrawn",
};

export const REGIONS = ["Central", "North", "Northeast", "East", "South"] as const;

export function formatTHB(value: number): string {
  return value.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}