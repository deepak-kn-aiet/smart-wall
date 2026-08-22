// TypeScript definitions for authentication domain matching FastAPI backend contracts

export interface User {
  id: string;
  name: string;
  email: string;
  phone?: string | null;
  company_name?: string | null;
  company_address?: string | null;
  gst_number?: string | null;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface RegisterRequest {
  name: string;
  email: string;
  password: string;
  phone?: string | null;
  company_name?: string | null;
  company_address?: string | null;
  gst_number?: string | null;
}

export interface ValidationErrorDetail {
  loc: (string | number)[];
  msg: string;
  type: string;
}

export interface ApiErrorDetail {
  detail?: string | ValidationErrorDetail[];
}
