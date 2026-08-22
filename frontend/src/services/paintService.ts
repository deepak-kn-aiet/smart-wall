import api from './api';
import type {
  PaintBrand,
  PaintBrandListParams,
  PaintBrandListResponse,
  PaintProduct,
  PaintProductListParams,
  PaintProductListResponse,
  PaintPack,
} from '../types/paint';

export const paintService = {
  /**
   * Fetch paginated list of paint catalog brands.
   */
  getPaintBrands: async (
    params?: PaintBrandListParams
  ): Promise<PaintBrandListResponse> => {
    const response = await api.get<PaintBrandListResponse>('/paint-brands', {
      params,
    });
    return response.data;
  },

  /**
   * Fetch a single paint brand by ID.
   */
  getPaintBrand: async (brandId: string): Promise<PaintBrand> => {
    const response = await api.get<PaintBrand>(
      `/paint-brands/${encodeURIComponent(brandId)}`
    );
    return response.data;
  },

  /**
   * Fetch paginated list of paint products matching filter criteria.
   */
  getPaintProducts: async (
    params?: PaintProductListParams
  ): Promise<PaintProductListResponse> => {
    const response = await api.get<PaintProductListResponse>('/paints', {
      params,
    });
    return response.data;
  },

  /**
   * Fetch details of a single paint product by ID.
   */
  getPaintProduct: async (paintId: string): Promise<PaintProduct> => {
    const response = await api.get<PaintProduct>(
      `/paints/${encodeURIComponent(paintId)}`
    );
    return response.data;
  },

  /**
   * Fetch available pack size choices for a paint product.
   */
  getPaintPacks: async (paintId: string): Promise<PaintPack[]> => {
    const response = await api.get<PaintPack[]>(
      `/paints/${encodeURIComponent(paintId)}/packs`
    );
    return response.data;
  },
};
