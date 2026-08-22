export type QuotationStatus =
  | 'DRAFT'
  | 'ISSUED'
  | 'ACCEPTED'
  | 'REJECTED'
  | 'EXPIRED'
  | 'CANCELLED';

export interface CustomerSnapshot {
  name?: string | null;
  email?: string | null;
  phone?: string | null;
  address?: string | null;
}

export interface QuotationItem {
  id: string;
  quotation_id: string;
  item_type: string;
  source_id?: string | null;
  description: string;
  quantity: number;
  unit: string;
  unit_price: number | string;
  total_price: number | string;
  created_at?: string;
  updated_at?: string;
}

export interface Quotation {
  id: string;
  quotation_number: string;
  estimate_id: string;
  customer_id: string;
  parent_quotation_id?: string | null;
  revision_number: number;
  status: QuotationStatus;
  issue_date: string;
  valid_until?: string | null;

  issued_at?: string | null;
  accepted_at?: string | null;
  rejected_at?: string | null;
  cancelled_at?: string | null;
  expired_at?: string | null;

  subtotal: number | string;
  discount_percentage: number;
  discount_amount: number | string;
  tax_percentage: number;
  tax_amount: number | string;
  final_total: number | string;

  customer?: CustomerSnapshot;
  customer_name_snapshot?: string | null;
  building_name?: string | null;
  building_name_snapshot?: string | null;
  notes?: string | null;

  items?: QuotationItem[];

  created_at: string;
  updated_at: string;
}

export interface QuotationCreate {
  estimate_id: string;
  valid_until?: string | null;
  notes?: string | null;
}

export interface QuotationRevise {
  estimate_id: string;
  valid_until?: string | null;
  notes?: string | null;
}

export interface QuotationWorkflowReasonRequest {
  reason?: string | null;
}

export interface QuotationListParams {
  page?: number;
  limit?: number;
}

export interface QuotationListResponse {
  items: Quotation[];
  total: number;
  page: number;
  limit: number;
  pages: number;
}

export interface QuotationRevisionItem {
  id: string;
  quotation_number: string;
  revision_number: number;
  parent_quotation_id?: string | null;
  estimate_id: string;
  status: QuotationStatus;
  issue_date: string;
  final_total: number | string;
  created_at: string;
}

export interface QuotationRevisionListResponse {
  items: QuotationRevisionItem[];
  total: number;
}
