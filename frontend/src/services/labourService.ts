import api from './api';
import type {
  LabourRole,
  LabourRoleListParams,
  LabourRoleListResponse,
  LabourWorkType,
  LabourWorkTypeListParams,
  LabourWorkTypeListResponse,
  LabourRate,
  LabourRateListParams,
  LabourRateListResponse,
} from '../types/labour';

export const labourService = {
  /**
   * Fetch paginated list of labour roles.
   */
  getLabourRoles: async (
    params?: LabourRoleListParams
  ): Promise<LabourRoleListResponse> => {
    const response = await api.get<LabourRoleListResponse>('/labour-roles', {
      params,
    });
    return response.data;
  },

  /**
   * Fetch details of a single labour role by ID.
   */
  getLabourRole: async (roleId: string): Promise<LabourRole> => {
    const response = await api.get<LabourRole>(
      `/labour-roles/${encodeURIComponent(roleId)}`
    );
    return response.data;
  },

  /**
   * Fetch paginated list of labour work types.
   */
  getLabourWorkTypes: async (
    params?: LabourWorkTypeListParams
  ): Promise<LabourWorkTypeListResponse> => {
    const response = await api.get<LabourWorkTypeListResponse>(
      '/labour-work-types',
      { params }
    );
    return response.data;
  },

  /**
   * Fetch details of a single labour work type by ID.
   */
  getLabourWorkType: async (workTypeId: string): Promise<LabourWorkType> => {
    const response = await api.get<LabourWorkType>(
      `/labour-work-types/${encodeURIComponent(workTypeId)}`
    );
    return response.data;
  },

  /**
   * Fetch paginated list of labour rates matching filter criteria.
   */
  getLabourRates: async (
    params?: LabourRateListParams
  ): Promise<LabourRateListResponse> => {
    const response = await api.get<LabourRateListResponse>('/labour-rates', {
      params,
    });
    return response.data;
  },

  /**
   * Fetch details of a single labour rate by ID.
   */
  getLabourRate: async (rateId: string): Promise<LabourRate> => {
    const response = await api.get<LabourRate>(
      `/labour-rates/${encodeURIComponent(rateId)}`
    );
    return response.data;
  },
};
