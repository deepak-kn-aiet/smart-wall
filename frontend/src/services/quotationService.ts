import api from './api';
import type {
  Quotation,
  QuotationCreate,
  QuotationRevise,
  QuotationWorkflowReasonRequest,
  QuotationListParams,
  QuotationListResponse,
  QuotationRevisionListResponse,
} from '../types/quotation';

export const quotationService = {
  /**
   * Fetch paginated list of user's quotations.
   */
  async getQuotations(params?: QuotationListParams): Promise<QuotationListResponse> {
    const response = await api.get<QuotationListResponse>('/quotations', { params });
    return response.data;
  },

  /**
   * Fetch a single quotation by ID.
   */
  async getQuotation(quotationId: string): Promise<Quotation> {
    const response = await api.get<Quotation>(`/quotations/${quotationId}`);
    return response.data;
  },

  /**
   * Fetch a single quotation by quotation number.
   */
  async getQuotationByNumber(quotationNumber: string): Promise<Quotation> {
    const response = await api.get<Quotation>(`/quotations/number/${quotationNumber}`);
    return response.data;
  },

  /**
   * Create a new formal quotation snapshot from a finalized estimate.
   */
  async createQuotation(data: QuotationCreate): Promise<Quotation> {
    const response = await api.post<Quotation>('/quotations', data);
    return response.data;
  },

  /**
   * Revise an existing quotation with a new finalized estimate.
   */
  async reviseQuotation(quotationId: string, data: QuotationRevise): Promise<Quotation> {
    const response = await api.post<Quotation>(`/quotations/${quotationId}/revise`, data);
    return response.data;
  },

  /**
   * List all revisions in the quotation chain.
   */
  async getQuotationRevisions(quotationId: string): Promise<QuotationRevisionListResponse> {
    const response = await api.get<QuotationRevisionListResponse>(`/quotations/${quotationId}/revisions`);
    return response.data;
  },

  /**
   * Issue quotation (DRAFT -> ISSUED).
   */
  async issueQuotation(quotationId: string): Promise<Quotation> {
    const response = await api.post<Quotation>(`/quotations/${quotationId}/issue`);
    return response.data;
  },

  /**
   * Accept quotation (ISSUED -> ACCEPTED).
   */
  async acceptQuotation(quotationId: string): Promise<Quotation> {
    const response = await api.post<Quotation>(`/quotations/${quotationId}/accept`);
    return response.data;
  },

  /**
   * Reject quotation (ISSUED -> REJECTED).
   */
  async rejectQuotation(
    quotationId: string,
    data?: QuotationWorkflowReasonRequest
  ): Promise<Quotation> {
    const response = await api.post<Quotation>(`/quotations/${quotationId}/reject`, data);
    return response.data;
  },

  /**
   * Cancel quotation (DRAFT or ISSUED -> CANCELLED).
   */
  async cancelQuotation(
    quotationId: string,
    data?: QuotationWorkflowReasonRequest
  ): Promise<Quotation> {
    const response = await api.post<Quotation>(`/quotations/${quotationId}/cancel`, data);
    return response.data;
  },

  /**
   * Expire quotation (ISSUED -> EXPIRED).
   */
  async expireQuotation(quotationId: string): Promise<Quotation> {
    const response = await api.post<Quotation>(`/quotations/${quotationId}/expire`);
    return response.data;
  },

  /**
   * Generate and download PDF for a quotation.
   * Returns response blob for browser download trigger.
   */
  async downloadQuotationPdf(quotationId: string): Promise<Blob> {
    const response = await api.get(`/quotations/${quotationId}/pdf`, {
      responseType: 'blob',
    });
    return response.data;
  },
};
