import React, { useState, useEffect, useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import {
  DoorOpen,
  ArrowLeft,
  RefreshCw,
  AlertCircle,
  Building2,
  CheckCircle2,
  XCircle,
  Maximize2,
  Plus,
  Pencil,
  Trash2,
} from 'lucide-react';
import { roomService } from '../services/roomService';
import { buildingService } from '../services/buildingService';
import type { Room } from '../types/room';
import type { Building } from '../types/building';
import { ConfirmDialog } from '../components/ui/confirm-dialog';

export const RoomsPage: React.FC = () => {
  const { building_id } = useParams<{ building_id: string }>();

  const [building, setBuilding] = useState<Building | null>(null);
  const [rooms, setRooms] = useState<Room[]>([]);
  const [total, setTotal] = useState<number>(0);

  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Deletion state
  const [roomToDelete, setRoomToDelete] = useState<Room | null>(null);
  const [isDeletingRoom, setIsDeletingRoom] = useState<boolean>(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);
  const [deleteSuccess, setDeleteSuccess] = useState<string | null>(null);

  const fetchData = useCallback(async () => {
    if (!building_id) {
      setError('Invalid building ID.');
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      // Fetch parent building information
      const buildingData = await buildingService.getBuilding(building_id);
      setBuilding(buildingData);

      // Fetch list of rooms in this building
      const roomsData = await roomService.getRooms(building_id);
      setRooms(roomsData.items);
      setTotal(roomsData.total);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 404) {
        setError('Building not found or unavailable.');
      } else {
        setError('Unable to load rooms. Please check your connection and try again.');
      }
    } finally {
      setIsLoading(false);
    }
  }, [building_id]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  // Handle confirmed deletion of a room
  const handleConfirmDelete = async () => {
    if (!roomToDelete) return;
    setIsDeletingRoom(true);
    setDeleteError(null);
    setDeleteSuccess(null);

    try {
      await roomService.deleteRoom(roomToDelete.id);
      const deletedName = roomToDelete.name;
      setRoomToDelete(null);
      setDeleteSuccess(`Room "${deletedName}" deleted successfully.`);
      fetchData();
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 404) {
        setDeleteError('Room not found or it may have already been deleted.');
        setRoomToDelete(null);
        fetchData();
      } else {
        setDeleteError('Unable to delete room. Please try again.');
        setRoomToDelete(null);
      }
    } finally {
      setIsDeletingRoom(false);
    }
  };

  // Format square feet helper
  const formatSqFt = (val: number): string => {
    return `${val.toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 2 })} sq ft`;
  };

  return (
    <div className="space-y-6">
      {/* Top Header Section */}
      <div className="space-y-3">
        <Link
          to="/buildings"
          className="inline-flex items-center space-x-2 text-sm font-medium text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Buildings</span>
        </Link>

        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight flex items-center gap-2.5">
              <DoorOpen className="w-7 h-7 text-indigo-400" />
              <span>Rooms</span>
            </h1>
            <p className="text-sm text-slate-400 mt-1">
              Manage rooms and surface dimensions for this building.
            </p>
          </div>

          <div className="flex items-center space-x-3">
            {building && (
              <div className="flex items-center space-x-3 bg-slate-900/80 border border-slate-800 rounded-xl px-4 py-2 text-xs">
                <Building2 className="w-4 h-4 text-indigo-400 shrink-0" />
                <div className="flex flex-col">
                  <span className="text-slate-500 font-semibold uppercase tracking-wider text-[10px]">
                    Building Context
                  </span>
                  <span className="font-bold text-slate-200">{building.name}</span>
                </div>
              </div>
            )}

            {building_id && (
              <Link
                to={`/buildings/${building_id}/rooms/new`}
                className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold shadow-lg shadow-indigo-600/20 transition-all border border-indigo-500/30 shrink-0"
              >
                <Plus className="w-4 h-4" />
                <span>Add Room</span>
              </Link>
            )}
          </div>
        </div>
      </div>

      {/* Deletion Success Alert */}
      {deleteSuccess && (
        <div className="p-4 rounded-xl bg-emerald-950/60 border border-emerald-800/80 text-emerald-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-2.5">
            <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0" />
            <span>{deleteSuccess}</span>
          </div>
          <button
            onClick={() => setDeleteSuccess(null)}
            className="text-xs text-emerald-400 hover:text-emerald-200 font-medium transition-colors cursor-pointer"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Deletion Error Alert */}
      {deleteError && (
        <div className="p-4 rounded-xl bg-red-950/60 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-2.5">
            <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
            <span>{deleteError}</span>
          </div>
          <button
            onClick={() => setDeleteError(null)}
            className="text-xs text-red-400 hover:text-red-200 font-medium transition-colors cursor-pointer"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Main Content Card */}
      <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm overflow-hidden">
        {/* Count Bar Header */}
        <div className="p-4 sm:p-5 border-b border-slate-800/80 flex items-center justify-between">
          <div className="flex items-center space-x-2 text-xs font-semibold text-slate-400 uppercase tracking-wider">
            <Maximize2 className="w-4 h-4 text-indigo-400" />
            <span>Configured Rooms</span>
          </div>

          <div className="text-xs font-medium text-slate-400">
            {!isLoading && !error && (
              <span>
                Total Rooms: <strong className="text-slate-200 font-semibold">{total}</strong>
              </span>
            )}
          </div>
        </div>

        {/* Error Alert State */}
        {error && (
          <div className="m-6 p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
            <div className="flex items-center space-x-2.5">
              <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
              <span>{error}</span>
            </div>
            <button
              onClick={fetchData}
              className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Retry</span>
            </button>
          </div>
        )}

        {/* Table Loading Skeleton State */}
        {isLoading && !error && (
          <div className="p-6 space-y-4">
            {[...Array(4)].map((_, i) => (
              <div
                key={i}
                className="h-12 bg-slate-800/40 rounded-xl animate-pulse flex items-center px-4 justify-between"
              >
                <div className="w-1/5 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/6 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/6 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/12 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/5 h-4 bg-slate-700/50 rounded" />
              </div>
            ))}
          </div>
        )}

        {/* Empty State (No Rooms Found) */}
        {!isLoading && !error && rooms.length === 0 && (
          <div className="py-16 px-6 text-center space-y-3">
            <div className="w-14 h-14 rounded-2xl bg-indigo-600/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mx-auto mb-2">
              <DoorOpen className="w-7 h-7" />
            </div>
            <h3 className="text-lg font-semibold text-slate-200">No rooms yet</h3>
            <p className="text-sm text-slate-400 max-w-sm mx-auto">
              This building doesn't have any rooms configured yet.
            </p>
          </div>
        )}

        {/* Rooms Data Table */}
        {!isLoading && !error && rooms.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-950/60 text-xs font-semibold text-slate-400 uppercase tracking-wider border-b border-slate-800/80">
                <tr>
                  <th scope="col" className="px-6 py-4">Room</th>
                  <th scope="col" className="px-6 py-4">Dimensions (L×W×H)</th>
                  <th scope="col" className="px-6 py-4">Openings</th>
                  <th scope="col" className="px-6 py-4">Ceiling</th>
                  <th scope="col" className="px-6 py-4">Gross Wall</th>
                  <th scope="col" className="px-6 py-4">Ceiling Area</th>
                  <th scope="col" className="px-6 py-4">Paintable Wall</th>
                  <th scope="col" className="px-6 py-4 text-indigo-300">Total Paintable</th>
                  <th scope="col" className="px-6 py-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {rooms.map((r) => (
                  <tr key={r.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="px-6 py-4 font-semibold text-slate-100 whitespace-nowrap">
                      <div className="flex items-center space-x-2.5">
                        <div className="w-7 h-7 rounded-lg bg-indigo-950/60 border border-indigo-500/20 text-indigo-400 flex items-center justify-center text-xs font-bold shrink-0">
                          {r.name.charAt(0).toUpperCase()}
                        </div>
                        <span>{r.name}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300 font-mono text-xs">
                      {r.length} × {r.width} × {r.height} ft
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-400 text-xs space-y-0.5">
                      <div>Doors: <strong className="text-slate-200">{r.door_count}</strong> ({r.door_area} sq ft)</div>
                      <div>Windows: <strong className="text-slate-200">{r.window_count}</strong> ({r.window_area} sq ft)</div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {r.ceiling_required ? (
                        <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-emerald-950/60 text-emerald-300 border border-emerald-800/60">
                          <CheckCircle2 className="w-3 h-3 text-emerald-400" />
                          <span>Required</span>
                        </span>
                      ) : (
                        <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-800 text-slate-400 border border-slate-700/80">
                          <XCircle className="w-3 h-3 text-slate-500" />
                          <span>Not required</span>
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300 font-medium text-xs">
                      {formatSqFt(r.wall_area)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300 font-medium text-xs">
                      {formatSqFt(r.ceiling_area)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300 font-medium text-xs">
                      {formatSqFt(r.paintable_wall_area)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap font-bold text-indigo-300 text-xs">
                      {formatSqFt(r.total_paintable_area)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <div className="flex items-center justify-end space-x-2">
                        <Link
                          to={`/buildings/${building_id}/rooms/${r.id}/edit`}
                          aria-label="Edit room"
                          className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700/80 transition-colors"
                        >
                          <Pencil className="w-3.5 h-3.5 text-indigo-400" />
                          <span>Edit</span>
                        </Link>
                        <button
                          onClick={() => setRoomToDelete(r)}
                          aria-label="Delete room"
                          className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-red-950/40 hover:bg-red-900/60 text-red-300 text-xs font-semibold border border-red-800/60 transition-colors cursor-pointer"
                        >
                          <Trash2 className="w-3.5 h-3.5 text-red-400" />
                          <span>Delete</span>
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Delete Confirmation Dialog */}
      <ConfirmDialog
        isOpen={roomToDelete !== null}
        onClose={() => setRoomToDelete(null)}
        onConfirm={handleConfirmDelete}
        title="Delete Room?"
        description={`Are you sure you want to permanently delete "${roomToDelete?.name || 'this room'}"? This action cannot be undone.`}
        confirmLabel="Delete Room"
        cancelLabel="Cancel"
        isDeleting={isDeletingRoom}
      />
    </div>
  );
};
