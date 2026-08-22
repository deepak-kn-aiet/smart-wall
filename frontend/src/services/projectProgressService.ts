import api from './api';
import type { ProjectProgressSummary } from '../types/projectProgress';

export const projectProgressService = {
  /**
   * Fetch read-only project progress summary derived from construction stages.
   */
  getProjectProgress: async (projectId: string): Promise<ProjectProgressSummary> => {
    const response = await api.get<ProjectProgressSummary>(`/projects/${projectId}/progress`);
    return response.data;
  },
};
