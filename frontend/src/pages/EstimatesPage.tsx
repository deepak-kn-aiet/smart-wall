import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import {
  Calculator,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  AlertCircle,
  CheckCircle2,
  Filter,
  Trash2,
  Clock,
  Building2,
  User as UserIcon,
  Plus,
  Eye,
} from 'lucide-react';
import { estimateService } from '../services/estimateService';
import { customerService } from '../services/customerService';
import { buildingService } from '../services/buildingService';
import type { Estimate } from '../types/estimate';
import type { Customer } from '../types/customer';
import type { Building } from '../types/building';
import { ConfirmDialog } from '../components/ui/confirm-dialog';

export const EstimatesPage: React.FC = () => {
  const [estimates, setEstimates] = useState<Estimate[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [buildings, setBuildings] = useState<Building[]>([]);

  const [customerMap, setCustomerMap] = useState<{ [id: string]: string }>({});
  const [buildingMap, setBuildingMap] = useState<{ [id: string]: string }>({});

  // Filter & Pagination state
  const [selectedCustomerId, setSelectedCustomerId] = useState<string>('');
  const [selectedBuildingId, setSelectedBuildingId] = useState<string>('');
  const [selectedStatus, setSelectedStatus] = useState<string>('');

  const [total, setTotal] = useState<number>(0);
  const [page, setPage] = useState<number>(1);
  const [limit] = useState<number>(20);
  const [pages, setPages] = useState<number>(1);

  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Deletion state
  const [estimateToDelete, setEstimateToDelete] = useState<Estimate | null>(null);
  const [isDeleting, setIsDeleting] = useState<boolean>(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);
  const [deleteSuccess, setDeleteSuccess] = useState<string | null>(null);

  // Load customer and building lookups in background for display names
  const fetchLookups = useCallback(async () => {
    try {
      const [custRes, buildRes] = await Promise.all([
        customerService.getCustomers({ limit: 100 }),
        buildingService.getBuildings({ limit: 100 }),
      ]);

      setCustomers(custRes.items);
      const cMap: { [id: string]: string } = {};
      custRes.items.forEach((c) => {
        cMap[c.id] = c.name;
      });
      setCustomerMap(cMap);

      setBuildings(buildRes.items);
      const bMap: { [id: string]: string } = {};
      buildRes.items.forEach((b) => {
        bMap[b.id] = b.name;
      });
      setBuildingMap(bMap);
    } catch {
      // Non-blocking lookup loading failure
    }
  }, []);

  useEffect(() => {
    fetchLookups();
  }, [fetchLookups]);

  // Fetch estimates list from backend estimateService
  const fetchEstimates = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const data = await estimateService.getEstimates({
        customer_id: selectedCustomerId || undefined,
        building_id: selectedBuildingId || undefined,
        status: selectedStatus || undefined,
        page,
        limit,
      });
      setEstimates(data.items);
      setTotal(data.total);
      setPages(data.pages || 1);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 401) {
        // Handled by global auth interceptor
      } else {
        setError('Unable to load estimates. Please check your connection and try again.');
      }
    } finally {
      setIsLoading(false);
    }
  }, [selectedCustomerId, selectedBuildingId, selectedStatus, page, limit]);

  useEffect(() => {
    fetchEstimates();
  }, [fetchEstimates]);

  // Handle filter changes
  const handleCustomerFilterChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setSelectedCustomerId(e.target.value);
    setPage(1);
  };

  const handleBuildingFilterChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setSelectedBuildingId(e.target.value);
    setPage(1);
  };

  const handleStatusFilterChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setSelectedStatus(e.target.value);
    setPage(1);
  };

  // Handle confirmed deletion of an estimate
  const handleConfirmDelete = async () => {
    if (!estimateToDelete) return;
    setIsDeleting(true);
    setDeleteError(null);
    setDeleteSuccess(null);

    try {
      await estimateService.deleteEstimate(estimateToDelete.id);
      const deletedTitle = estimateToDelete.title || estimateToDelete.estimate_number;
      setEstimateToDelete(null);
      setDeleteSuccess(`Estimate "${deletedTitle}" deleted successfully.`);

      // Pagination recovery if last item on page > 1 was deleted
      if (estimates.length === 1 && page > 1) {
        setPage((prev) => prev - 1);
      } else {
        fetchEstimates();
      }
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 404) {
        setDeleteError('Estimate not found or it may have already been deleted.');
        setEstimateToDelete(null);
        fetchEstimates();
      } else {
        setDeleteError('Unable to delete estimate. Please try again.');
        setEstimateToDelete(null);
      }
    } finally {
      setIsDeleting(false);
    }
  };

  // Helper formatting routines
  const formatCurrency = (val: number | string): string => {
    const num = typeof val === 'string' ? parseFloat(val) : val;
    if (isNaN(num)) return '$0.00';
    return `$${num.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  };

  const formatDate = (dateStr: string): string => {
    try {
      return new Date(dateStr).toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
      });
    } catch {
      return dateStr;
    }
  };

  // Render status badge
  const renderStatusBadge = (status: string) => {
    switch (status.toUpperCase()) {
      case 'FINALIZED':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-950/60 text-emerald-300 border border-emerald-800/60">
            <CheckCircle2 className="w-3 h-3 text-emerald-400" />
            <span>Finalized</span>
          </span>
        );
      case 'CANCELLED':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-slate-800 text-slate-400 border border-slate-700/80">
            <span>Cancelled</span>
          </span>
        );
      case 'DRAFT':
      default:
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-950/60 text-amber-300 border border-amber-800/60">
            <Clock className="w-3 h-3 text-amber-400" />
            <span>Draft</span>
          </span>
        );
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight flex items-center gap-2.5">
            <Calculator className="w-7 h-7 text-indigo-400" />
            <span>Estimates</span>
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Manage cost estimates and breakdown calculations for customer buildings.
          </p>
        </div>

        <Link
          to="/estimates/new"
          className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold shadow-lg shadow-indigo-600/20 transition-all border border-indigo-500/30 shrink-0 self-start sm:self-auto"
        >
          <Plus className="w-4 h-4" />
          <span>Create Estimate</span>
        </Link>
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
        {/* Toolbar & Filters */}
        <div className="p-4 sm:p-5 border-b border-slate-800/80 flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="flex items-center space-x-2 text-xs font-semibold text-slate-400 uppercase tracking-wider">
            <Filter className="w-4 h-4 text-indigo-400" />
            <span>Filter Estimates</span>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            {/* Status Filter */}
            <select
              aria-label="Filter by status"
              value={selectedStatus}
              onChange={handleStatusFilterChange}
              className="bg-slate-950/80 border border-slate-800 text-slate-200 text-xs rounded-xl px-3 py-2 focus:outline-none focus:border-indigo-500 transition-colors"
            >
              <option value="">All Statuses</option>
              <option value="DRAFT">Draft</option>
              <option value="FINALIZED">Finalized</option>
              <option value="CANCELLED">Cancelled</option>
            </select>

            {/* Customer Filter */}
            <select
              aria-label="Filter by customer"
              value={selectedCustomerId}
              onChange={handleCustomerFilterChange}
              className="bg-slate-950/80 border border-slate-800 text-slate-200 text-xs rounded-xl px-3 py-2 focus:outline-none focus:border-indigo-500 transition-colors max-w-[200px]"
            >
              <option value="">All Customers</option>
              {customers.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>

            {/* Building Filter */}
            <select
              aria-label="Filter by building"
              value={selectedBuildingId}
              onChange={handleBuildingFilterChange}
              className="bg-slate-950/80 border border-slate-800 text-slate-200 text-xs rounded-xl px-3 py-2 focus:outline-none focus:border-indigo-500 transition-colors max-w-[200px]"
            >
              <option value="">All Buildings</option>
              {buildings.map((b) => (
                <option key={b.id} value={b.id}>
                  {b.name}
                </option>
              ))}
            </select>
          </div>
        </div>

        {/* Count Header Bar */}
        <div className="px-5 py-3 bg-slate-950/40 border-b border-slate-800/60 flex items-center justify-between text-xs text-slate-400 font-medium">
          <span>
            Showing <strong className="text-slate-200 font-semibold">{estimates.length}</strong> of{' '}
            <strong className="text-slate-200 font-semibold">{total}</strong> estimates
          </span>
          {pages > 1 && (
            <span>
              Page {page} of {pages}
            </span>
          )}
        </div>

        {/* Error Alert */}
        {error && (
          <div className="m-6 p-4 rounded-xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
            <div className="flex items-center space-x-2.5">
              <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
              <span>{error}</span>
            </div>
            <button
              onClick={fetchEstimates}
              className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Retry</span>
            </button>
          </div>
        )}

        {/* Skeleton Loading State */}
        {isLoading && !error && (
          <div className="p-6 space-y-4">
            {[...Array(4)].map((_, i) => (
              <div
                key={i}
                className="h-14 bg-slate-800/40 rounded-xl animate-pulse flex items-center px-4 justify-between"
              >
                <div className="w-1/6 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/4 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/6 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/8 h-4 bg-slate-700/50 rounded" />
              </div>
            ))}
          </div>
        )}

        {/* Empty State */}
        {!isLoading && !error && estimates.length === 0 && (
          <div className="py-16 px-6 text-center space-y-3">
            <div className="w-14 h-14 rounded-2xl bg-indigo-600/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mx-auto mb-2">
              <Calculator className="w-7 h-7" />
            </div>
            <h3 className="text-lg font-semibold text-slate-200">No estimates found</h3>
            <p className="text-sm text-slate-400 max-w-sm mx-auto">
              {selectedCustomerId || selectedBuildingId || selectedStatus
                ? 'No estimates match your active filter criteria. Try resetting filters.'
                : 'No estimates have been created yet.'}
            </p>
          </div>
        )}

        {/* Estimates Table */}
        {!isLoading && !error && estimates.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-950/60 text-xs font-semibold text-slate-400 uppercase tracking-wider border-b border-slate-800/80">
                <tr>
                  <th scope="col" className="px-6 py-4">Estimate #</th>
                  <th scope="col" className="px-6 py-4">Title</th>
                  <th scope="col" className="px-6 py-4">Customer</th>
                  <th scope="col" className="px-6 py-4">Building</th>
                  <th scope="col" className="px-6 py-4">Status</th>
                  <th scope="col" className="px-6 py-4 text-right">Subtotal</th>
                  <th scope="col" className="px-6 py-4 text-right">Grand Total</th>
                  <th scope="col" className="px-6 py-4">Created</th>
                  <th scope="col" className="px-6 py-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {estimates.map((e) => (
                  <tr key={e.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="px-6 py-4 font-mono font-bold text-indigo-300 whitespace-nowrap text-xs">
                      {e.estimate_number}
                    </td>
                    <td className="px-6 py-4 font-semibold text-slate-100 whitespace-nowrap">
                      {e.title}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300 text-xs">
                      <div className="flex items-center space-x-1.5">
                        <UserIcon className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                        <span>{customerMap[e.customer_id] || `${e.customer_id.substring(0, 8)}...`}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300 text-xs">
                      <div className="flex items-center space-x-1.5">
                        <Building2 className="w-3.5 h-3.5 text-indigo-400 shrink-0" />
                        <span>{buildingMap[e.building_id] || `${e.building_id.substring(0, 8)}...`}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {renderStatusBadge(e.status)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right font-mono text-xs text-slate-300">
                      {formatCurrency(e.subtotal)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right font-mono font-bold text-xs text-indigo-300">
                      {formatCurrency(e.total)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-xs text-slate-400">
                      {formatDate(e.created_at)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <div className="flex items-center justify-end space-x-2">
                        <Link
                          to={`/estimates/${e.id}`}
                          aria-label="View estimate details"
                          className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700/80 transition-colors"
                        >
                          <Eye className="w-3.5 h-3.5 text-indigo-400" />
                          <span>View</span>
                        </Link>
                        <button
                          onClick={() => setEstimateToDelete(e)}
                          aria-label="Delete estimate"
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

        {/* Pagination Footer */}
        {!isLoading && !error && pages > 1 && (
          <div className="p-4 border-t border-slate-800/80 flex items-center justify-between">
            <span className="text-xs text-slate-400">
              Page <strong className="text-slate-200">{page}</strong> of{' '}
              <strong className="text-slate-200">{pages}</strong>
            </span>
            <div className="flex items-center space-x-2">
              <button
                onClick={() => setPage((prev) => Math.max(prev - 1, 1))}
                disabled={page === 1}
                className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-slate-200 text-xs font-medium transition-colors cursor-pointer disabled:cursor-not-allowed"
              >
                <ChevronLeft className="w-4 h-4" />
                <span>Previous</span>
              </button>
              <button
                onClick={() => setPage((prev) => Math.min(prev + 1, pages))}
                disabled={page === pages}
                className="inline-flex items-center space-x-1 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 disabled:opacity-50 text-slate-200 text-xs font-medium transition-colors cursor-pointer disabled:cursor-not-allowed"
              >
                <span>Next</span>
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Delete Confirmation Modal */}
      <ConfirmDialog
        isOpen={estimateToDelete !== null}
        onClose={() => setEstimateToDelete(null)}
        onConfirm={handleConfirmDelete}
        title="Delete Estimate?"
        description={`Are you sure you want to permanently delete estimate "${estimateToDelete?.title || estimateToDelete?.estimate_number || 'this estimate'}"? This action cannot be undone.`}
        confirmLabel="Delete Estimate"
        cancelLabel="Cancel"
        isDeleting={isDeleting}
      />
    </div>
  );
};
