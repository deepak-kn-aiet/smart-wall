import type { BuildingAreaSummaryResponse } from './building';

export type { BuildingAreaSummaryResponse };

export interface Room {
  id: string;
  building_id: string;
  name: string;
  length: number;
  width: number;
  height: number;
  door_count: number;
  window_count: number;
  door_area: number;
  window_area: number;
  ceiling_required: boolean;

  wall_area: number;
  ceiling_area: number;
  paintable_wall_area: number;
  total_paintable_area: number;

  created_at: string;
  updated_at: string;
}

export interface RoomCreate {
  name: string;
  length: number;
  width: number;
  height: number;
  door_count?: number;
  window_count?: number;
  door_area?: number;
  window_area?: number;
  ceiling_required?: boolean;
}

export interface RoomUpdate {
  name?: string;
  length?: number;
  width?: number;
  height?: number;
  door_count?: number;
  window_count?: number;
  door_area?: number;
  window_area?: number;
  ceiling_required?: boolean;
}

export interface RoomListResponse {
  items: Room[];
  total: number;
}
