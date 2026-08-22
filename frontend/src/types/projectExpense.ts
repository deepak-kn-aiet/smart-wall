export interface ProjectExpense {
  id: string;
  project_id: string;
  category: string;
  description: string;
  amount: number;
  expense_date: string;
  created_at: string;
  updated_at: string;
}

export interface ProjectExpenseCreate {
  category: string;
  description: string;
  amount: number;
  expense_date: string;
}

export interface ProjectExpenseUpdate {
  category?: string;
  description?: string;
  amount?: number;
  expense_date?: string;
}

export interface ProjectExpenseListResponse {
  items: ProjectExpense[];
  total: number;
}
