export interface Building {
  id: string;
  customer_id: string;
  name: string;
  building_type: string;
  number_of_floors: number;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface BuildingCreate {
  customer_id: string;
  name: string;
  building_type?: string;
  number_of_floors?: number;
  notes?: string | null;
}

export interface BuildingUpdate {
  name?: string;
  building_type?: string;
  number_of_floors?: number;
  notes?: string | null;
}

export interface BuildingListResponse {
  items: Building[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}

export interface BuildingAreaSummaryResponse {
  building_id: string;
  total_wall_area: number;
  total_ceiling_area: number;
  total_paintable_wall_area: number;
  total_paintable_area: number;
  room_count: number;
}

export interface BuildingListParams {
  customer_id?: string;
  page?: number;
  limit?: number;
}
