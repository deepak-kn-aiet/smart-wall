export interface ProjectLabour {
  id: string;
  project_id: string;
  labour_role_id: string;
  work_type_id: string;
  labour_rate_id: string;
  role_name?: string | null;
  work_type_name?: string | null;
  rate_amount?: number | null;
  rate_unit?: string | null;
  planned_quantity: number;
  created_at: string;
  updated_at: string;
}

export interface ProjectLabourCreate {
  labour_role_id: string;
  work_type_id: string;
  labour_rate_id: string;
  planned_quantity: number;
}

export interface ProjectLabourUpdate {
  planned_quantity?: number;
}

export interface ProjectLabourListResponse {
  items: ProjectLabour[];
  total: number;
}
