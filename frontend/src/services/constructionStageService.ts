import api from './api';
import type {
  ConstructionStage,
  ConstructionStageListResponse,
} from '../types/constructionStage';

export const constructionStageService = {
  /**
   * Fetch all construction stages for a project.
   */
  getProjectStages: async (projectId: string): Promise<ConstructionStageListResponse> => {
    const response = await api.get<ConstructionStageListResponse>(`/projects/${projectId}/stages`);
    return response.data;
  },

  /**
   * Fetch a single construction stage by ID.
   */
  getConstructionStage: async (stageId: string): Promise<ConstructionStage> => {
    const response = await api.get<ConstructionStage>(`/stages/${stageId}`);
    return response.data;
  },

  /**
   * Start a construction stage (transitions PENDING -> IN_PROGRESS).
   */
  startConstructionStage: async (stageId: string): Promise<ConstructionStage> => {
    const response = await api.post<ConstructionStage>(`/stages/${stageId}/start`);
    return response.data;
  },

  /**
   * Complete a construction stage (transitions IN_PROGRESS -> COMPLETED).
   */
  completeConstructionStage: async (stageId: string): Promise<ConstructionStage> => {
    const response = await api.post<ConstructionStage>(`/stages/${stageId}/complete`);
    return response.data;
  },
};
