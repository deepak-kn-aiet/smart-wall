import api from './api';
import type {
  ProjectMaterial,
  ProjectMaterialCreate,
  ProjectMaterialListResponse,
  ProjectMaterialUpdate,
} from '../types/projectMaterial';

export const projectMaterialService = {
  /**
   * List all material site tracking records for a project.
   */
  getProjectMaterials: async (projectId: string): Promise<ProjectMaterialListResponse> => {
    const response = await api.get<ProjectMaterialListResponse>(`/projects/${projectId}/materials`);
    return response.data;
  },

  /**
   * Create a new site material delivery/consumption tracking record for a project.
   */
  createProjectMaterial: async (
    projectId: string,
    data: ProjectMaterialCreate
  ): Promise<ProjectMaterial> => {
    const response = await api.post<ProjectMaterial>(`/projects/${projectId}/materials`, data);
    return response.data;
  },

  /**
   * Retrieve a single project material tracking record by ID.
   */
  getProjectMaterial: async (projectId: string, id: string): Promise<ProjectMaterial> => {
    const response = await api.get<ProjectMaterial>(`/projects/${projectId}/materials/${id}`);
    return response.data;
  },

  /**
   * Update site quantities for a project material record.
   */
  updateProjectMaterial: async (
    projectId: string,
    id: string,
    data: ProjectMaterialUpdate
  ): Promise<ProjectMaterial> => {
    const response = await api.put<ProjectMaterial>(`/projects/${projectId}/materials/${id}`, data);
    return response.data;
  },

  /**
   * Delete a project material tracking record.
   */
  deleteProjectMaterial: async (projectId: string, id: string): Promise<void> => {
    await api.delete(`/projects/${projectId}/materials/${id}`);
  },
};
