import api from './api';
import type {
  Project,
  ProjectCreate,
  ProjectUpdate,
  ProjectListResponse,
} from '../types/project';

export const projectService = {
  /**
   * Fetch paginated list of projects owned by authenticated user.
   */
  getProjects: async (params?: {
    customer_id?: string;
    building_id?: string;
    page?: number;
    limit?: number;
  }): Promise<ProjectListResponse> => {
    const response = await api.get<ProjectListResponse>('/projects', { params });
    return response.data;
  },

  /**
   * Fetch a single project by ID.
   */
  getProject: async (projectId: string): Promise<Project> => {
    const response = await api.get<Project>(`/projects/${projectId}`);
    return response.data;
  },

  /**
   * Create a new project foundation instance from an accepted quotation.
   */
  createProject: async (data: ProjectCreate): Promise<Project> => {
    const response = await api.post<Project>('/projects', data);
    return response.data;
  },

  /**
   * Update an existing project.
   */
  updateProject: async (projectId: string, data: ProjectUpdate): Promise<Project> => {
    const response = await api.put<Project>(`/projects/${projectId}`, data);
    return response.data;
  },

  /**
   * Delete a project by ID.
   */
  deleteProject: async (projectId: string): Promise<void> => {
    await api.delete(`/projects/${projectId}`);
  },
};
