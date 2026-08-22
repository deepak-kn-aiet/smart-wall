import api from './api';
import type {
  ProjectLabour,
  ProjectLabourCreate,
  ProjectLabourListResponse,
  ProjectLabourUpdate,
} from '../types/projectLabour';

export const projectLabourService = {
  /**
   * List all labour assignment requirements for a project.
   */
  getProjectLabour: async (projectId: string): Promise<ProjectLabourListResponse> => {
    const response = await api.get<ProjectLabourListResponse>(`/projects/${projectId}/labour`);
    return response.data;
  },

  /**
   * Record a new project labour requirement assignment.
   */
  createProjectLabour: async (
    projectId: string,
    data: ProjectLabourCreate
  ): Promise<ProjectLabour> => {
    const response = await api.post<ProjectLabour>(`/projects/${projectId}/labour`, data);
    return response.data;
  },

  /**
   * Retrieve details of a single project labour assignment record by ID.
   */
  getProjectLabourItem: async (projectId: string, id: string): Promise<ProjectLabour> => {
    const response = await api.get<ProjectLabour>(`/projects/${projectId}/labour/${id}`);
    return response.data;
  },

  /**
   * Update planned quantity for a project labour record.
   */
  updateProjectLabour: async (
    projectId: string,
    id: string,
    data: ProjectLabourUpdate
  ): Promise<ProjectLabour> => {
    const response = await api.put<ProjectLabour>(`/projects/${projectId}/labour/${id}`, data);
    return response.data;
  },

  /**
   * Delete a project labour assignment record.
   */
  deleteProjectLabour: async (projectId: string, id: string): Promise<void> => {
    await api.delete(`/projects/${projectId}/labour/${id}`);
  },
};
