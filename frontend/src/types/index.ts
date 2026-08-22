// Shared base types foundation for Smart Building Painting Cost Estimator

export interface ApiResponse<T = unknown> {
  success: boolean;
  message?: string;
  data?: T;
}

export * from './auth';
export * from './customer';
export * from './building';
export * from './room';
export * from './paint';
export * from './material';
export * from './labour';
export * from './estimate';
export * from './quotation';
export * from './project';
export * from './constructionStage';
export * from './projectProgress';
export * from './projectMaterial';
export * from './projectLabour';
export * from './projectExpense';
export * from './projectWorker';
