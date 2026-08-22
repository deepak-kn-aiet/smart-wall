import api from './api';
import type {
  Material,
  MaterialListParams,
  MaterialListResponse,
} from '../types/material';

export const materialService = {
  /**
   * Fetch paginated list of material catalog items.
   */
  getMaterials: async (
    params?: MaterialListParams
  ): Promise<MaterialListResponse> => {
    const response = await api.get<MaterialListResponse>('/materials', {
      params,
    });
    return response.data;
  },

  /**
   * Fetch details of a single material catalog item by ID.
   */
  getMaterial: async (materialId: string): Promise<Material> => {
    const response = await api.get<Material>(
      `/materials/${encodeURIComponent(materialId)}`
    );
    return response.data;
  },
};
