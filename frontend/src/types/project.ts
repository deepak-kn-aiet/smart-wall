export type ProjectStatus = 'PLANNING';

export interface Project {
  id: string;
  name: string;
  customer_id: string;
  building_id: string;
  quotation_id: string;
  user_id: string;
  status: ProjectStatus;
  created_at: string;
  updated_at: string;
}

export interface ProjectCreate {
  name: string;
  customer_id: string;
  building_id: string;
  quotation_id: string;
}

export interface ProjectUpdate {
  name?: string;
}

export interface ProjectListResponse {
  items: Project[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}
