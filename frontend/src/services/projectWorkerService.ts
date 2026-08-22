import api from './api';
import type {
  ProjectWorker,
  ProjectWorkerCreate,
  ProjectWorkerListResponse,
  ProjectWorkerUpdate,
} from '../types/projectWorker';

export const projectWorkerService = {
  /**
   * List all site workers assigned to a project.
   */
  getProjectWorkers: async (projectId: string): Promise<ProjectWorkerListResponse> => {
    const response = await api.get<ProjectWorkerListResponse>(`/projects/${projectId}/workers`);
    return response.data;
  },

  /**
   * Assign a new site worker to a project.
   */
  createProjectWorker: async (
    projectId: string,
    data: ProjectWorkerCreate
  ): Promise<ProjectWorker> => {
    const response = await api.post<ProjectWorker>(`/projects/${projectId}/workers`, data);
    return response.data;
  },

  /**
   * Retrieve details of a single project worker record by ID.
   */
  getProjectWorker: async (projectId: string, workerId: string): Promise<ProjectWorker> => {
    const response = await api.get<ProjectWorker>(`/projects/${projectId}/workers/${workerId}`);
    return response.data;
  },

  /**
   * Update a project worker assignment.
   */
  updateProjectWorker: async (
    projectId: string,
    workerId: string,
    data: ProjectWorkerUpdate
  ): Promise<ProjectWorker> => {
    const response = await api.put<ProjectWorker>(
      `/projects/${projectId}/workers/${workerId}`,
      data
    );
    return response.data;
  },

  /**
   * Delete a project worker assignment.
   */
  deleteProjectWorker: async (projectId: string, workerId: string): Promise<void> => {
    await api.delete(`/projects/${projectId}/workers/${workerId}`);
  },
};
