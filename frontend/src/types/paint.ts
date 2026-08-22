export interface PaintBrand {
  id: string;
  name: string;
  description: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface PaintBrandListParams {
  include_inactive?: boolean;
  page?: number;
  limit?: number;
}

export interface PaintBrandListResponse {
  items: PaintBrand[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}

export interface PaintPack {
  id: string;
  paint_product_id: string;
  pack_size_litres: number;
  price: number | string;
  is_active: boolean;
}

export interface PaintProduct {
  id: string;
  brand_id: string;
  name: string;
  paint_type: string;
  finish: string;
  description: string | null;
  coverage_sqft_per_litre: number;
  recommended_coats: number;
  price_per_litre: number | string;
  is_active: boolean;
  brand: PaintBrand | null;
  packs: PaintPack[];
}

export interface PaintProductListParams {
  brand_id?: string;
  paint_type?: string;
  finish?: string;
  search?: string;
  min_price?: number;
  max_price?: number;
  include_inactive?: boolean;
  page?: number;
  limit?: number;
}

export interface PaintProductListResponse {
  items: PaintProduct[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}
