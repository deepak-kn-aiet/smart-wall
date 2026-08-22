import api from './api';
import type {
  Room,
  RoomCreate,
  RoomUpdate,
  RoomListResponse,
  BuildingAreaSummaryResponse,
} from '../types/room';

export const roomService = {
  getRooms: async (buildingId: string): Promise<RoomListResponse> => {
    const response = await api.get<RoomListResponse>(
      `/buildings/${encodeURIComponent(buildingId)}/rooms`
    );
    return response.data;
  },

  getRoom: async (roomId: string): Promise<Room> => {
    const response = await api.get<Room>(`/rooms/${encodeURIComponent(roomId)}`);
    return response.data;
  },

  createRoom: async (buildingId: string, data: RoomCreate): Promise<Room> => {
    const response = await api.post<Room>(
      `/buildings/${encodeURIComponent(buildingId)}/rooms`,
      data
    );
    return response.data;
  },

  updateRoom: async (roomId: string, data: RoomUpdate): Promise<Room> => {
    const response = await api.put<Room>(`/rooms/${encodeURIComponent(roomId)}`, data);
    return response.data;
  },

  deleteRoom: async (roomId: string): Promise<void> => {
    await api.delete(`/rooms/${encodeURIComponent(roomId)}`);
  },

  getBuildingAreaSummary: async (buildingId: string): Promise<BuildingAreaSummaryResponse> => {
    const response = await api.get<BuildingAreaSummaryResponse>(
      `/buildings/${encodeURIComponent(buildingId)}/area-summary`
    );
    return response.data;
  },
};
