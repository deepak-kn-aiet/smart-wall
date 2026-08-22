import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import {
  Users,
  Search,
  Plus,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  X,
  AlertCircle,
  CheckCircle2,
  Building,
  Pencil,
  Trash2,
} from 'lucide-react';
import { customerService } from '../services/customerService';
import type { Customer } from '../types/customer';
import { ConfirmDialog } from '../components/ui/confirm-dialog';

export const CustomersPage: React.FC = () => {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [total, setTotal] = useState<number>(0);
  const [page, setPage] = useState<number>(1);
  const [limit] = useState<number>(20);
  const [pages, setPages] = useState<number>(1);
  const [search, setSearch] = useState<string>('');
  const [debouncedSearch, setDebouncedSearch] = useState<string>('');
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Deletion state
  const [customerToDelete, setCustomerToDelete] = useState<Customer | null>(null);
  const [isDeletingCustomer, setIsDeletingCustomer] = useState<boolean>(false);
  const [deleteError, setDeleteError] = useState<string | null>(null);
  const [deleteSuccess, setDeleteSuccess] = useState<string | null>(null);

  // Debounce search input changes by 400ms and reset page to 1
  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(search);
      setPage(1);
    }, 400);
    return () => clearTimeout(timer);
  }, [search]);

  // Fetch customers from existing customerService
  const fetchCustomers = useCallback(async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await customerService.getCustomers({
        page,
        limit,
        search: debouncedSearch.trim() || undefined,
      });
      setCustomers(data.items);
      setTotal(data.total);
      setPages(data.pages || 1);
    } catch (err) {
      setError('Unable to load customers. Please check your connection and try again.');
    } finally {
      setIsLoading(false);
    }
  }, [page, limit, debouncedSearch]);

  useEffect(() => {
    fetchCustomers();
  }, [fetchCustomers]);

  // Handle confirmed deletion
  const handleConfirmDelete = async () => {
    if (!customerToDelete) return;
    setIsDeletingCustomer(true);
    setDeleteError(null);
    setDeleteSuccess(null);

    try {
      await customerService.deleteCustomer(customerToDelete.id);
      const deletedName = customerToDelete.name;
      setCustomerToDelete(null);
      setDeleteSuccess(`Customer "${deletedName}" deleted successfully.`);

      // Pagination edge case: if deleting sole customer on current page > 1, go to page - 1
      if (customers.length === 1 && page > 1) {
        setPage((prev) => prev - 1);
      } else {
        fetchCustomers();
      }
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 404) {
        setDeleteError('Customer not found or has already been deleted.');
        setCustomerToDelete(null);
        fetchCustomers();
      } else {
        setDeleteError('Unable to delete customer. Please try again.');
        setCustomerToDelete(null);
      }
    } finally {
      setIsDeletingCustomer(false);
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
            <Users className="w-7 h-7 text-indigo-400" />
            <span>Customers</span>
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Manage your customers and their contact information.
          </p>
        </div>

        <div>
          <Link
            to="/customers/new"
            className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold shadow-lg shadow-indigo-600/20 transition-all border border-indigo-500/30"
          >
            <Plus className="w-4 h-4" />
            <span>Add Customer</span>
          </Link>
        </div>
      </div>

      {/* Deletion Alerts */}
      {deleteSuccess && (
        <div className="p-4 rounded-xl bg-emerald-950/60 border border-emerald-800/80 text-emerald-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-2.5">
            <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0" />
            <span>{deleteSuccess}</span>
          </div>
          <button
            onClick={() => setDeleteSuccess(null)}
            className="text-emerald-400 hover:text-emerald-200 transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {deleteError && (
        <div className="p-4 rounded-xl bg-red-950/60 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-2.5">
            <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
            <span>{deleteError}</span>
          </div>
          <button
            onClick={() => setDeleteError(null)}
            className="text-red-400 hover:text-red-200 transition-colors"
          >
            <X className="w-4 h-4" />
          </button>
        </div>
      )}

      {/* Main Content Card */}
      <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm overflow-hidden">
        {/* Search Bar Container */}
        <div className="p-4 sm:p-5 border-b border-slate-800/80 flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="relative w-full sm:w-80">
            <Search className="w-4 h-4 absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search customers..."
              className="w-full pl-10 pr-9 py-2 bg-slate-950/80 border border-slate-700/80 rounded-xl text-slate-100 placeholder-slate-500 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-colors"
            />
            {search && (
              <button
                onClick={() => setSearch('')}
                className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-200 transition-colors"
                aria-label="Clear search"
              >
                <X className="w-4 h-4" />
              </button>
            )}
          </div>

          <div className="text-xs text-slate-400 font-medium">
            {total > 0 && <span>Total Customers: <strong className="text-slate-200 font-semibold">{total}</strong></span>}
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
              onClick={fetchCustomers}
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
                <div className="w-1/4 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/5 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/4 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/6 h-4 bg-slate-700/50 rounded" />
              </div>
            ))}
          </div>
        )}

        {/* Empty State (No Customers Yet) */}
        {!isLoading && !error && customers.length === 0 && !debouncedSearch && (
          <div className="py-16 px-6 text-center space-y-3">
            <div className="w-14 h-14 rounded-2xl bg-indigo-600/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mx-auto mb-2">
              <Users className="w-7 h-7" />
            </div>
            <h3 className="text-lg font-semibold text-slate-200">No customers yet</h3>
            <p className="text-sm text-slate-400 max-w-sm mx-auto">
              Add your first customer to get started creating painting cost estimates and quotations.
            </p>
          </div>
        )}

        {/* Empty State (No Search Results) */}
        {!isLoading && !error && customers.length === 0 && debouncedSearch && (
          <div className="py-16 px-6 text-center space-y-3">
            <div className="w-14 h-14 rounded-2xl bg-slate-800/60 border border-slate-700/60 text-slate-400 flex items-center justify-center mx-auto mb-2">
              <Search className="w-7 h-7" />
            </div>
            <h3 className="text-lg font-semibold text-slate-200">No customers found</h3>
            <p className="text-sm text-slate-400 max-w-sm mx-auto">
              No customers matched "{debouncedSearch}". Try a different search term.
            </p>
            <button
              onClick={() => setSearch('')}
              className="inline-flex items-center space-x-1.5 text-xs text-indigo-400 hover:text-indigo-300 font-medium transition-colors pt-2"
            >
              <span>Clear search filter</span>
            </button>
          </div>
        )}

        {/* Customer Data Table */}
        {!isLoading && !error && customers.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-950/60 text-xs font-semibold text-slate-400 uppercase tracking-wider border-b border-slate-800/80">
                <tr>
                  <th scope="col" className="px-6 py-4">Name</th>
                  <th scope="col" className="px-6 py-4">Phone</th>
                  <th scope="col" className="px-6 py-4">Email</th>
                  <th scope="col" className="px-6 py-4">Address</th>
                  <th scope="col" className="px-6 py-4">Created</th>
                  <th scope="col" className="px-6 py-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {customers.map((customer) => (
                  <tr
                    key={customer.id}
                    className="hover:bg-slate-800/40 transition-colors"
                  >
                    <td className="px-6 py-4 font-semibold text-slate-100 whitespace-nowrap">
                      <div className="flex items-center space-x-3">
                        <div className="w-8 h-8 rounded-lg bg-indigo-950/60 border border-indigo-500/20 text-indigo-400 flex items-center justify-center text-xs font-bold shrink-0">
                          {customer.name.charAt(0).toUpperCase()}
                        </div>
                        <span>{customer.name}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300">
                      {customer.phone || '—'}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300">
                      {customer.email || '—'}
                    </td>
                    <td className="px-6 py-4 text-slate-400 max-w-[220px] truncate">
                      {customer.address ? (
                        <span className="flex items-center gap-1.5" title={customer.address}>
                          <Building className="w-3.5 h-3.5 text-slate-500 shrink-0" />
                          <span className="truncate">{customer.address}</span>
                        </span>
                      ) : (
                        '—'
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-400 text-xs">
                      {formatDate(customer.created_at)}
                    </td>
                    <td className="px-6 py-4 text-right whitespace-nowrap">
                      <div className="inline-flex items-center space-x-2">
                        <Link
                          to={`/customers/${customer.id}/edit`}
                          className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium border border-slate-700/80 transition-colors"
                          title="Edit customer"
                        >
                          <Pencil className="w-3.5 h-3.5 text-indigo-400" />
                          <span>Edit</span>
                        </Link>

                        <button
                          onClick={() => setCustomerToDelete(customer)}
                          className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-lg bg-red-950/40 hover:bg-red-900/60 text-red-300 hover:text-red-200 text-xs font-medium border border-red-800/40 transition-colors cursor-pointer"
                          title="Delete customer"
                          aria-label={`Delete customer ${customer.name}`}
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
        {!isLoading && !error && customers.length > 0 && (
          <div className="p-4 sm:p-5 border-t border-slate-800/80 flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="text-xs text-slate-400 font-medium">
              Showing <strong className="text-slate-200">{startItem}–{endItem}</strong> of{' '}
              <strong className="text-slate-200">{total}</strong> customers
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

      {/* Confirmation Dialog for Customer Deletion */}
      <ConfirmDialog
        isOpen={!!customerToDelete}
        onClose={() => setCustomerToDelete(null)}
        onConfirm={handleConfirmDelete}
        title="Delete Customer?"
        description={
          customerToDelete
            ? `Are you sure you want to delete "${customerToDelete.name}"? This action cannot be undone.`
            : 'Are you sure you want to delete this customer?'
        }
        confirmLabel="Delete Customer"
        isDeleting={isDeletingCustomer}
      />
    </div>
  );
};
