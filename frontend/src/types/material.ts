export interface Material {
  id: string;
  name: string;
  category: string;
  unit: string;
  consumption_rate: number | null;
  consumption_unit: string | null;
  price: number | string;
  description: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface MaterialListParams {
  category?: string;
  search?: string;
  include_inactive?: boolean;
  page?: number;
  limit?: number;
}

export interface MaterialListResponse {
  items: Material[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}
