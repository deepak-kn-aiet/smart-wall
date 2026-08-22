import type { PaintPack } from './paint';

export type EstimateStatus = 'DRAFT' | 'FINALIZED' | 'CANCELLED';

export interface EstimateItem {
  id: string;
  estimate_id: string;
  item_type: string; // 'PAINT' | 'MATERIAL' | 'LABOUR'
  description: string;
  quantity: number;
  unit: string;
  unit_price: number | string;
  total_price: number | string;
  source_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface Estimate {
  id: string;
  customer_id: string;
  building_id: string;
  estimate_number: string;
  title: string;
  status: EstimateStatus;
  notes: string | null;
  subtotal: number | string;
  discount: number | string;
  tax: number | string;
  total: number | string;
  items: EstimateItem[];
  created_at: string;
  updated_at: string;
}

export interface EstimateCreate {
  customer_id: string;
  building_id: string;
  title: string;
  notes?: string | null;
}

export interface EstimateUpdate {
  title?: string | null;
  notes?: string | null;
  status?: EstimateStatus | null;
}

export interface EstimateListParams {
  customer_id?: string;
  building_id?: string;
  status?: string;
  page?: number;
  limit?: number;
}

export interface EstimateListResponse {
  items: Estimate[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}

export interface PaintCalculationRequest {
  paint_product_id: string;
  coats?: number;
  wastage_percentage?: number;
  include_ceilings?: boolean;
}

export interface PaintCalculationResponse {
  estimate_id: string;
  paint_product_id: string;
  paint_product_name: string;
  brand_name: string;
  paintable_area_sqft: number;
  coverage_sqft_per_litre: number;
  coats: number;
  wastage_percentage: number;
  base_quantity_litres: number;
  wastage_quantity_litres: number;
  required_quantity_litres: number;
  price_per_litre: number | string;
  paint_cost: number | string;
  available_packs: PaintPack[];
}

export interface MaterialCalculationRequest {
  material_id: string;
  area_scope?: 'WALLS' | 'CEILINGS' | 'TOTAL_PAINTABLE_AREA' | string;
}

export interface MaterialCalculationResponse {
  estimate_id: string;
  material_id: string;
  material_name: string;
  category: string;
  area_sqft: number;
  area_scope: string;
  consumption_rate: number;
  consumption_unit: string;
  required_quantity: number;
  unit: string;
  price: number | string;
  material_cost: number | string;
}

export interface LabourCalculationRequest {
  labour_rate_id: string;
  area_scope?: 'WALLS' | 'CEILINGS' | 'TOTAL_PAINTABLE_AREA' | string | null;
  coats?: number | null;
  labour_days?: number | null;
  labour_hours?: number | null;
}

export interface LabourCalculationResponse {
  estimate_id: string;
  labour_rate_id: string;
  labour_role_id: string;
  labour_role_name: string;
  work_type_id: string;
  work_type_name: string;
  rate: number | string;
  unit: string;
  area_sqft: number | null;
  room_count: number | null;
  coats: number | null;
  labour_days: number | null;
  labour_hours: number | null;
  labour_quantity: number;
  labour_cost: number | string;
}

export interface EstimateCalculateRequest {
  paint?: PaintCalculationRequest[];
  materials?: MaterialCalculationRequest[];
  labour?: LabourCalculationRequest[];
  discount_percentage?: number;
  tax_percentage?: number;
}

export interface EstimateCalculationResponse {
  estimate_id: string;
  estimate_number: string;
  status: string;
  paint_subtotal: number | string;
  material_subtotal: number | string;
  labour_subtotal: number | string;
  subtotal: number | string;
  discount_percentage: number;
  discount_amount: number | string;
  taxable_amount: number | string;
  tax_percentage: number;
  tax_amount: number | string;
  final_total: number | string;
  items: EstimateItem[];
}
