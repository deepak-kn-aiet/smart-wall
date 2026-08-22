import api from './api';
import type {
  Estimate,
  EstimateCreate,
  EstimateUpdate,
  EstimateListParams,
  EstimateListResponse,
  PaintCalculationRequest,
  PaintCalculationResponse,
  MaterialCalculationRequest,
  MaterialCalculationResponse,
  LabourCalculationRequest,
  LabourCalculationResponse,
  EstimateCalculateRequest,
  EstimateCalculationResponse,
} from '../types/estimate';

export const estimateService = {
  /**
   * Fetch paginated list of estimates owned by the user.
   */
  getEstimates: async (
    params?: EstimateListParams
  ): Promise<EstimateListResponse> => {
    const response = await api.get<EstimateListResponse>('/estimates', {
      params,
    });
    return response.data;
  },

  /**
   * Fetch details of a single estimate by ID.
   */
  getEstimate: async (estimateId: string): Promise<Estimate> => {
    const response = await api.get<Estimate>(
      `/estimates/${encodeURIComponent(estimateId)}`
    );
    return response.data;
  },

  /**
   * Create a new draft estimate.
   */
  createEstimate: async (data: EstimateCreate): Promise<Estimate> => {
    const response = await api.post<Estimate>('/estimates', data);
    return response.data;
  },

  /**
   * Update metadata or status of a draft estimate.
   */
  updateEstimate: async (
    estimateId: string,
    data: EstimateUpdate
  ): Promise<Estimate> => {
    const response = await api.put<Estimate>(
      `/estimates/${encodeURIComponent(estimateId)}`,
      data
    );
    return response.data;
  },

  /**
   * Delete a draft estimate.
   */
  deleteEstimate: async (estimateId: string): Promise<void> => {
    await api.delete(`/estimates/${encodeURIComponent(estimateId)}`);
  },

  /**
   * Calculate paint requirements and cost preview for an estimate.
   */
  calculatePaint: async (
    estimateId: string,
    data: PaintCalculationRequest
  ): Promise<PaintCalculationResponse> => {
    const response = await api.post<PaintCalculationResponse>(
      `/estimates/${encodeURIComponent(estimateId)}/paint-calculation`,
      data
    );
    return response.data;
  },

  /**
   * Calculate material requirements and cost preview for an estimate.
   */
  calculateMaterial: async (
    estimateId: string,
    data: MaterialCalculationRequest
  ): Promise<MaterialCalculationResponse> => {
    const response = await api.post<MaterialCalculationResponse>(
      `/estimates/${encodeURIComponent(estimateId)}/material-calculation`,
      data
    );
    return response.data;
  },

  /**
   * Calculate labour requirements and cost preview for an estimate.
   */
  calculateLabour: async (
    estimateId: string,
    data: LabourCalculationRequest
  ): Promise<LabourCalculationResponse> => {
    const response = await api.post<LabourCalculationResponse>(
      `/estimates/${encodeURIComponent(estimateId)}/labour-calculation`,
      data
    );
    return response.data;
  },

  /**
   * Calculate full estimate costs (paint, material, labour, discount, tax) and persist calculation snapshot.
   */
  calculateEstimate: async (
    estimateId: string,
    data: EstimateCalculateRequest
  ): Promise<EstimateCalculationResponse> => {
    const response = await api.post<EstimateCalculationResponse>(
      `/estimates/${encodeURIComponent(estimateId)}/calculate`,
      data
    );
    return response.data;
  },

  /**
   * Fetch the persisted calculation snapshot for an estimate.
   */
  getEstimateCalculation: async (
    estimateId: string
  ): Promise<EstimateCalculationResponse> => {
    const response = await api.get<EstimateCalculationResponse>(
      `/estimates/${encodeURIComponent(estimateId)}/calculation`
    );
    return response.data;
  },

  /**
   * Finalize a draft estimate and freeze calculation snapshot.
   */
  finalizeEstimate: async (
    estimateId: string
  ): Promise<EstimateCalculationResponse> => {
    const response = await api.post<EstimateCalculationResponse>(
      `/estimates/${encodeURIComponent(estimateId)}/finalize`
    );
    return response.data;
  },
};
