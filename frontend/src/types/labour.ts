export interface LabourRole {
  id: string;
  name: string;
  description: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface LabourRoleListParams {
  search?: string;
  include_inactive?: boolean;
  page?: number;
  limit?: number;
}

export interface LabourRoleListResponse {
  items: LabourRole[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}

export interface LabourWorkType {
  id: string;
  name: string;
  description: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface LabourWorkTypeListParams {
  search?: string;
  include_inactive?: boolean;
  page?: number;
  limit?: number;
}

export interface LabourWorkTypeListResponse {
  items: LabourWorkType[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}

export interface LabourRate {
  id: string;
  labour_role_id: string;
  labour_role: LabourRole | null;
  work_type_id: string;
  work_type: LabourWorkType | null;
  rate: number | string;
  unit: string;
  description: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface LabourRateListParams {
  labour_role_id?: string;
  work_type_id?: string;
  unit?: string;
  search?: string;
  include_inactive?: boolean;
  page?: number;
  limit?: number;
}

export interface LabourRateListResponse {
  items: LabourRate[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}
