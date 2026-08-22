import api from './api';
import type {
  Building,
  BuildingCreate,
  BuildingUpdate,
  BuildingListResponse,
  BuildingAreaSummaryResponse,
  BuildingListParams,
} from '../types/building';

export const buildingService = {
  getBuildings: async (params?: BuildingListParams): Promise<BuildingListResponse> => {
    const response = await api.get<BuildingListResponse>('/buildings', {
      params: {
        customer_id: params?.customer_id || undefined,
        page: params?.page,
        limit: params?.limit,
      },
    });
    return response.data;
  },

  getBuilding: async (buildingId: string): Promise<Building> => {
    const response = await api.get<Building>(`/buildings/${encodeURIComponent(buildingId)}`);
    return response.data;
  },

  createBuilding: async (data: BuildingCreate): Promise<Building> => {
    const response = await api.post<Building>('/buildings', data);
    return response.data;
  },

  updateBuilding: async (buildingId: string, data: BuildingUpdate): Promise<Building> => {
    const response = await api.put<Building>(`/buildings/${encodeURIComponent(buildingId)}`, data);
    return response.data;
  },

  deleteBuilding: async (buildingId: string): Promise<void> => {
    await api.delete(`/buildings/${encodeURIComponent(buildingId)}`);
  },

  getAreaSummary: async (buildingId: string): Promise<BuildingAreaSummaryResponse> => {
    const response = await api.get<BuildingAreaSummaryResponse>(
      `/buildings/${encodeURIComponent(buildingId)}/area-summary`
    );
    return response.data;
  },
};
