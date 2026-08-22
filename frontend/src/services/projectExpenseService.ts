import api from './api';
import type {
  ProjectExpense,
  ProjectExpenseCreate,
  ProjectExpenseListResponse,
  ProjectExpenseUpdate,
} from '../types/projectExpense';

export const projectExpenseService = {
  /**
   * List all operational expenses recorded for a project.
   */
  getProjectExpenses: async (projectId: string): Promise<ProjectExpenseListResponse> => {
    const response = await api.get<ProjectExpenseListResponse>(`/projects/${projectId}/expenses`);
    return response.data;
  },

  /**
   * Record a new project expense item.
   */
  createProjectExpense: async (
    projectId: string,
    data: ProjectExpenseCreate
  ): Promise<ProjectExpense> => {
    const response = await api.post<ProjectExpense>(`/projects/${projectId}/expenses`, data);
    return response.data;
  },

  /**
   * Retrieve details of a single project expense record by ID.
   */
  getProjectExpense: async (projectId: string, id: string): Promise<ProjectExpense> => {
    const response = await api.get<ProjectExpense>(`/projects/${projectId}/expenses/${id}`);
    return response.data;
  },

  /**
   * Update a project expense record.
   */
  updateProjectExpense: async (
    projectId: string,
    id: string,
    data: ProjectExpenseUpdate
  ): Promise<ProjectExpense> => {
    const response = await api.put<ProjectExpense>(`/projects/${projectId}/expenses/${id}`, data);
    return response.data;
  },

  /**
   * Delete a project expense record.
   */
  deleteProjectExpense: async (projectId: string, id: string): Promise<void> => {
    await api.delete(`/projects/${projectId}/expenses/${id}`);
  },
};
