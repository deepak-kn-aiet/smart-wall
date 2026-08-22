import type { ConstructionStage } from './constructionStage';

export interface ProjectProgressSummary {
  project_id: string;
  total_stages: number;
  completed_stages: number;
  current_stage: ConstructionStage | null;
}
