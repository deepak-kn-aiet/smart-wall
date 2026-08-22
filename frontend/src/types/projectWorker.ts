export interface ProjectWorker {
  id: string;
  project_id: string;
  labour_role_id: string;
  name: string;
  phone: string;
  role_name?: string;
  created_at: string;
  updated_at: string;
}

export interface ProjectWorkerCreate {
  name: string;
  phone: string;
  labour_role_id: string;
}

export interface ProjectWorkerUpdate {
  name?: string;
  phone?: string;
  labour_role_id?: string;
}

export interface ProjectWorkerListResponse {
  items: ProjectWorker[];
  total: number;
}
