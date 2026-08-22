export interface ProjectMaterial {
  id: string;
  project_id: string;
  material_id: string;
  material_name?: string | null;
  material_category?: string | null;
  material_unit?: string | null;
  delivered_quantity: number;
  consumed_quantity: number;
  remaining_quantity: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectMaterialCreate {
  material_id: string;
  delivered_quantity: number;
  consumed_quantity: number;
}

export interface ProjectMaterialUpdate {
  delivered_quantity?: number;
  consumed_quantity?: number;
}

export interface ProjectMaterialListResponse {
  items: ProjectMaterial[];
  total: number;
}
