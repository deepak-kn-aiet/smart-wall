import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import {
  FileText,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  AlertCircle,
  CheckCircle2,
  Clock,
  Building2,
  User as UserIcon,
  Eye,
  XCircle,
  AlertTriangle,
  Plus,
} from 'lucide-react';
import { quotationService } from '../services/quotationService';
import type { Quotation } from '../types/quotation';

export const QuotationsPage: React.FC = () => {
  const [quotations, setQuotations] = useState<Quotation[]>([]);
  const [total, setTotal] = useState<number>(0);
  const [page, setPage] = useState<number>(1);
  const [limit] = useState<number>(20);
  const [pages, setPages] = useState<number>(1);

  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch quotations list from backend quotationService
  const fetchQuotations = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const data = await quotationService.getQuotations({ page, limit });
      setQuotations(data.items);
      setTotal(data.total);
      setPages(data.pages || 1);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 401) {
        // Handled by global auth interceptor
      } else {
        setError('Unable to load quotations. Please check your connection and try again.');
      }
    } finally {
      setIsLoading(false);
    }
  }, [page, limit]);

  useEffect(() => {
    fetchQuotations();
  }, [fetchQuotations]);

  // Helper formatting routines
  const formatCurrency = (val: number | string | undefined | null): string => {
    if (val === undefined || val === null) return '$0.00';
    const num = typeof val === 'string' ? parseFloat(val) : val;
    if (isNaN(num)) return '$0.00';
    return `$${num.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  };

  const formatDate = (dateStr: string | undefined | null): string => {
    if (!dateStr) return 'N/A';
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
      case 'ISSUED':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-950/60 text-indigo-300 border border-indigo-800/60">
            <FileText className="w-3 h-3 text-indigo-400" />
            <span>Issued</span>
          </span>
        );
      case 'ACCEPTED':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-950/60 text-emerald-300 border border-emerald-800/60">
            <CheckCircle2 className="w-3 h-3 text-emerald-400" />
            <span>Accepted</span>
          </span>
        );
      case 'REJECTED':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-red-950/60 text-red-300 border border-red-800/60">
            <XCircle className="w-3 h-3 text-red-400" />
            <span>Rejected</span>
          </span>
        );
      case 'EXPIRED':
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-orange-950/60 text-orange-300 border border-orange-800/60">
            <AlertTriangle className="w-3 h-3 text-orange-400" />
            <span>Expired</span>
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
            <FileText className="w-7 h-7 text-indigo-400" />
            <span>Quotations</span>
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            View formal price quotation snapshots generated from finalized building estimates.
          </p>
        </div>

        <Link
          to="/quotations/new"
          className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold shadow-lg shadow-indigo-600/20 transition-all border border-indigo-500/30 shrink-0 self-start sm:self-auto"
        >
          <Plus className="w-4 h-4" />
          <span>Create Quotation</span>
        </Link>
      </div>

      {/* Main Content Card */}
      <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm overflow-hidden">
        {/* Count Header Bar */}
        <div className="px-5 py-3 bg-slate-950/40 border-b border-slate-800/60 flex items-center justify-between text-xs text-slate-400 font-medium">
          <span>
            Showing <strong className="text-slate-200 font-semibold">{quotations.length}</strong> of{' '}
            <strong className="text-slate-200 font-semibold">{total}</strong> quotations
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
              onClick={fetchQuotations}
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
        {!isLoading && !error && quotations.length === 0 && (
          <div className="py-16 px-6 text-center space-y-3">
            <div className="w-14 h-14 rounded-2xl bg-indigo-600/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mx-auto mb-2">
              <FileText className="w-7 h-7" />
            </div>
            <h3 className="text-lg font-semibold text-slate-200">No quotations found</h3>
            <p className="text-sm text-slate-400 max-w-sm mx-auto">
              No formal quotations have been created yet. Quotations can be generated from finalized estimates.
            </p>
          </div>
        )}

        {/* Quotations Table */}
        {!isLoading && !error && quotations.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-950/60 text-xs font-semibold text-slate-400 uppercase tracking-wider border-b border-slate-800/80">
                <tr>
                  <th scope="col" className="px-6 py-4">Quotation #</th>
                  <th scope="col" className="px-6 py-4">Revision</th>
                  <th scope="col" className="px-6 py-4">Customer</th>
                  <th scope="col" className="px-6 py-4">Building</th>
                  <th scope="col" className="px-6 py-4">Status</th>
                  <th scope="col" className="px-6 py-4">Issue Date</th>
                  <th scope="col" className="px-6 py-4">Valid Until</th>
                  <th scope="col" className="px-6 py-4 text-right">Grand Total</th>
                  <th scope="col" className="px-6 py-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {quotations.map((q) => (
                  <tr key={q.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="px-6 py-4 font-mono font-bold text-indigo-300 whitespace-nowrap text-xs">
                      {q.quotation_number}
                    </td>
                    <td className="px-6 py-4 font-mono text-xs text-slate-400 whitespace-nowrap">
                      v{q.revision_number}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300 text-xs">
                      <div className="flex items-center space-x-1.5">
                        <UserIcon className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                        <span>
                          {q.customer?.name || q.customer_name_snapshot || `${q.customer_id.substring(0, 8)}...`}
                        </span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300 text-xs">
                      <div className="flex items-center space-x-1.5">
                        <Building2 className="w-3.5 h-3.5 text-indigo-400 shrink-0" />
                        <span>
                          {q.building_name_snapshot || 'N/A'}
                        </span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {renderStatusBadge(q.status)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-xs text-slate-400">
                      {formatDate(q.issue_date)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-xs text-slate-400">
                      {formatDate(q.valid_until)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right font-mono font-bold text-xs text-indigo-300">
                      {formatCurrency(q.final_total)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-sm font-medium">
                      <Link
                        to={`/quotations/${q.id}`}
                        aria-label="View quotation details"
                        className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700/80 transition-colors"
                      >
                        <Eye className="w-3.5 h-3.5 text-indigo-400" />
                        <span>View</span>
                      </Link>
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
    </div>
  );
};
