import api from './api';
import type {
  Customer,
  CustomerListResponse,
  CustomerCreateRequest,
  CustomerUpdateRequest,
  CustomerListParams,
} from '../types/customer';

export const customerService = {
  getCustomers: async (params?: CustomerListParams): Promise<CustomerListResponse> => {
    const response = await api.get<CustomerListResponse>('/customers', {
      params: {
        page: params?.page,
        limit: params?.limit,
        search: params?.search || undefined,
      },
    });
    return response.data;
  },

  getCustomer: async (customerId: string): Promise<Customer> => {
    const response = await api.get<Customer>(`/customers/${encodeURIComponent(customerId)}`);
    return response.data;
  },

  createCustomer: async (data: CustomerCreateRequest): Promise<Customer> => {
    const response = await api.post<Customer>('/customers', data);
    return response.data;
  },

  updateCustomer: async (customerId: string, data: CustomerUpdateRequest): Promise<Customer> => {
    const response = await api.put<Customer>(`/customers/${encodeURIComponent(customerId)}`, data);
    return response.data;
  },

  deleteCustomer: async (customerId: string): Promise<void> => {
    await api.delete(`/customers/${encodeURIComponent(customerId)}`);
  },
};
