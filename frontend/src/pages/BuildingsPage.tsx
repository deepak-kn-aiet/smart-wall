import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import {
  Building2,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  AlertCircle,
  CheckCircle2,
  Users,
  Filter,
  Plus,
  Pencil,
  Trash2,
  DoorOpen,
} from 'lucide-react';
import { buildingService } from '../services/buildingService';
import { customerService } from '../services/customerService';
import type { Building } from '../types/building';
import type { Customer } from '../types/customer';
import { ConfirmDialog } from '../components/ui/confirm-dialog';

export const BuildingsPage: React.FC = () => {
  const [buildings, setBuildings] = useState<Building[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [customerMap, setCustomerMap] = useState<{ [id: string]: string }>({});
  
  const [selectedCustomerId, setSelectedCustomerId] = useState<string>('');
  const [total, setTotal] = useState<number>(0);
  const [page, setPage] = useState<number>(1);
  const [limit] = useState<number>(20);
  const [pages, setPages] = useState<number>(1);

  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isLoadingCustomers, setIsLoadingCustomers] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Deletion state
  const [buildingToDelete, setBuildingToDelete] = useState<Building | null>(null);
  const [isDeletingBuilding, setIsDeletingBuilding] = useState<boolean>(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);
  const [deleteSuccess, setDeleteSuccess] = useState<string | null>(null);

  // Load customer options and build lookup map for customer names
  const fetchCustomers = useCallback(async () => {
    setIsLoadingCustomers(true);
    try {
      const data = await customerService.getCustomers({ limit: 100 });
      setCustomers(data.items);
      const map: { [id: string]: string } = {};
      data.items.forEach((c) => {
        map[c.id] = c.name;
      });
      setCustomerMap(map);
    } catch {
      // Non-blocking: if customer loading fails, buildings page still operates
    } finally {
      setIsLoadingCustomers(false);
    }
  }, []);

  useEffect(() => {
    fetchCustomers();
  }, [fetchCustomers]);

  // Fetch buildings from buildingService
  const fetchBuildings = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await buildingService.getBuildings({
        customer_id: selectedCustomerId || undefined,
        page,
        limit,
      });
      setBuildings(data.items);
      setTotal(data.total);
      setPages(data.pages || 1);
    } catch (err) {
      setError('Unable to load buildings. Please check your connection and try again.');
    } finally {
      setIsLoading(false);
    }
  }, [selectedCustomerId, page, limit]);

  useEffect(() => {
    fetchBuildings();
  }, [fetchBuildings]);

  // Reset page to 1 when selected customer filter changes
  const handleCustomerFilterChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setSelectedCustomerId(e.target.value);
    setPage(1);
  };

  // Handle confirmed deletion of a building
  const handleConfirmDelete = async () => {
    if (!buildingToDelete) return;
    setIsDeletingBuilding(true);
    setDeleteError(null);
    setDeleteSuccess(null);

    try {
      await buildingService.deleteBuilding(buildingToDelete.id);
      const deletedName = buildingToDelete.name;
      setBuildingToDelete(null);
      setDeleteSuccess(`Building "${deletedName}" deleted successfully.`);

      // Pagination edge case: if deleting sole building on current page > 1, go to page - 1
      if (buildings.length === 1 && page > 1) {
        setPage((prev) => prev - 1);
      } else {
        fetchBuildings();
      }
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 404) {
        setDeleteError('Building not found or has already been deleted.');
        setBuildingToDelete(null);
        fetchBuildings();
      } else {
        setDeleteError('Unable to delete building. Please try again.');
        setBuildingToDelete(null);
      }
    } finally {
      setIsDeletingBuilding(false);
    }
  };

  // Date formatting helper
  const formatDate = (isoString: string): string => {
    try {
      const date = new Date(isoString);
      if (isNaN(date.getTime())) return '—';
      return date.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
      });
    } catch {
      return '—';
    }
  };

  // Calculate pagination range display
  const startItem = total === 0 ? 0 : (page - 1) * limit + 1;
  const endItem = Math.min(page * limit, total);

  return (
    <div className="space-y-6">
      {/* Top Header Section */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight flex items-center gap-2.5">
            <Building2 className="w-7 h-7 text-indigo-400" />
            <span>Buildings</span>
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Manage buildings associated with your customers.
          </p>
        </div>

        <div>
          <Link
            to="/buildings/new"
            className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold shadow-lg shadow-indigo-600/20 transition-all border border-indigo-500/30"
          >
            <Plus className="w-4 h-4" />
            <span>Add Building</span>
          </Link>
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
        {/* Customer Filter Container */}
        <div className="p-4 sm:p-5 border-b border-slate-800/80 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex items-center space-x-3 w-full sm:w-auto">
            <div className="flex items-center space-x-2 text-xs font-semibold text-slate-400 uppercase tracking-wider shrink-0">
              <Filter className="w-4 h-4 text-indigo-400" />
              <span>Customer Filter:</span>
            </div>
            <select
              value={selectedCustomerId}
              onChange={handleCustomerFilterChange}
              disabled={isLoadingCustomers}
              className="w-full sm:w-64 bg-slate-950/80 border border-slate-700/80 rounded-xl text-slate-100 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-colors cursor-pointer disabled:opacity-50"
            >
              <option value="">All Customers</option>
              {customers.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>

          <div className="text-xs text-slate-400 font-medium">
            {total > 0 && (
              <span>
                Total Buildings: <strong className="text-slate-200 font-semibold">{total}</strong>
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
              onClick={fetchBuildings}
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
            {[...Array(5)].map((_, i) => (
              <div
                key={i}
                className="h-12 bg-slate-800/40 rounded-xl animate-pulse flex items-center px-4 justify-between"
              >
                <div className="w-1/5 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/4 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/6 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/12 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/5 h-4 bg-slate-700/50 rounded" />
              </div>
            ))}
          </div>
        )}

        {/* Empty State (No Buildings Found) */}
        {!isLoading && !error && buildings.length === 0 && (
          <div className="py-16 px-6 text-center space-y-3">
            <div className="w-14 h-14 rounded-2xl bg-indigo-600/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mx-auto mb-2">
              <Building2 className="w-7 h-7" />
            </div>
            <h3 className="text-lg font-semibold text-slate-200">
              {selectedCustomerId ? 'No buildings found for this customer' : 'No buildings found'}
            </h3>
            <p className="text-sm text-slate-400 max-w-sm mx-auto">
              {selectedCustomerId
                ? 'Try selecting "All Customers" or adding a building for this customer.'
                : 'Add your first building to start managing rooms and generating estimates.'}
            </p>
            {selectedCustomerId && (
              <button
                onClick={() => {
                  setSelectedCustomerId('');
                  setPage(1);
                }}
                className="inline-flex items-center space-x-1.5 text-xs text-indigo-400 hover:text-indigo-300 font-medium transition-colors pt-2 cursor-pointer"
              >
                <span>Clear customer filter</span>
              </button>
            )}
          </div>
        )}

        {/* Buildings Data Table */}
        {!isLoading && !error && buildings.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-950/60 text-xs font-semibold text-slate-400 uppercase tracking-wider border-b border-slate-800/80">
                <tr>
                  <th scope="col" className="px-6 py-4">Customer</th>
                  <th scope="col" className="px-6 py-4">Building</th>
                  <th scope="col" className="px-6 py-4">Type</th>
                  <th scope="col" className="px-6 py-4">Floors</th>
                  <th scope="col" className="px-6 py-4">Notes</th>
                  <th scope="col" className="px-6 py-4">Created</th>
                  <th scope="col" className="px-6 py-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {buildings.map((b) => (
                  <tr key={b.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap text-slate-200 font-medium">
                      <div className="flex items-center space-x-2">
                        <Users className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                        <span>{customerMap[b.customer_id] || 'Unknown customer'}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4 font-semibold text-slate-100 whitespace-nowrap">
                      <div className="flex items-center space-x-2.5">
                        <div className="w-7 h-7 rounded-lg bg-indigo-950/60 border border-indigo-500/20 text-indigo-400 flex items-center justify-center text-xs font-bold shrink-0">
                          {b.name.charAt(0).toUpperCase()}
                        </div>
                        <span>{b.name}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300">
                      <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-800 text-slate-300 border border-slate-700/80">
                        {b.building_type}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300 font-medium">
                      {b.number_of_floors}
                    </td>
                    <td className="px-6 py-4 text-slate-400 max-w-[220px] truncate">
                      {b.notes ? <span title={b.notes}>{b.notes}</span> : '—'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-400 text-xs">
                      {formatDate(b.created_at)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <div className="flex items-center justify-end space-x-2">
                        <Link
                          to={`/buildings/${b.id}/rooms`}
                          aria-label="View rooms"
                          className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-indigo-950/50 hover:bg-indigo-900/70 text-indigo-300 text-xs font-semibold border border-indigo-700/60 transition-colors"
                        >
                          <DoorOpen className="w-3.5 h-3.5 text-indigo-400" />
                          <span>View Rooms</span>
                        </Link>
                        <Link
                          to={`/buildings/${b.id}/edit`}
                          aria-label="Edit building"
                          className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700/80 transition-colors"
                        >
                          <Pencil className="w-3.5 h-3.5 text-indigo-400" />
                          <span>Edit</span>
                        </Link>
                        <button
                          onClick={() => setBuildingToDelete(b)}
                          aria-label="Delete building"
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

        {/* Pagination Bar */}
        {!isLoading && !error && buildings.length > 0 && (
          <div className="p-4 sm:p-5 border-t border-slate-800/80 flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="text-xs text-slate-400 font-medium">
              Showing <strong className="text-slate-200">{startItem}–{endItem}</strong> of{' '}
              <strong className="text-slate-200">{total}</strong> buildings
            </div>

            <div className="flex items-center space-x-2">
              <button
                onClick={() => setPage((prev) => Math.max(prev - 1, 1))}
                disabled={page <= 1 || isLoading}
                className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 disabled:opacity-40 disabled:cursor-not-allowed text-xs font-medium text-slate-200 transition-colors border border-slate-700/80 cursor-pointer"
              >
                <ChevronLeft className="w-3.5 h-3.5" />
                <span>Previous</span>
              </button>

              <span className="text-xs text-slate-400 px-2 font-medium">
                Page <strong className="text-slate-200">{page}</strong> of{' '}
                <strong className="text-slate-200">{pages}</strong>
              </span>

              <button
                onClick={() => setPage((prev) => Math.min(prev + 1, pages))}
                disabled={page >= pages || isLoading}
                className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 disabled:opacity-40 disabled:cursor-not-allowed text-xs font-medium text-slate-200 transition-colors border border-slate-700/80 cursor-pointer"
              >
                <span>Next</span>
                <ChevronRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Delete Confirmation Dialog */}
      <ConfirmDialog
        isOpen={buildingToDelete !== null}
        onClose={() => setBuildingToDelete(null)}
        onConfirm={handleConfirmDelete}
        title="Delete Building?"
        description={`Are you sure you want to delete "${buildingToDelete?.name || 'this building'}"? This action cannot be undone. All rooms associated with this building will also be permanently deleted.`}
        confirmLabel="Delete Building"
        cancelLabel="Cancel"
        isDeleting={isDeletingBuilding}
      />
    </div>
  );
};
