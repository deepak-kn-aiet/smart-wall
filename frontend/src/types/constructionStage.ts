export type ConstructionStageType =
  | 'PLANNING'
  | 'SITE_PREPARATION'
  | 'SURFACE_PRIMING'
  | 'FIRST_COAT'
  | 'SECOND_COAT'
  | 'INSPECTION'
  | 'COMPLETED';

export type ConstructionStageStatus = 'PENDING' | 'IN_PROGRESS' | 'COMPLETED';

export interface ConstructionStage {
  id: string;
  project_id: string;
  stage: ConstructionStageType;
  sequence: number;
  status: ConstructionStageStatus;
  started_at: string | null;
  completed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface ConstructionStageListResponse {
  items: ConstructionStage[];
  total: number;
}
