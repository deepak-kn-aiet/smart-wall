import React, { useState, useEffect, useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import {
  ArrowLeft,
  FileText,
  AlertCircle,
  CheckCircle2,
  RefreshCw,
  Clock,
  Building2,
  User as UserIcon,
  XCircle,
  AlertTriangle,
  Ban,
  Send,
  DollarSign,
  Mail,
  Phone,
  MapPin,
  MessageSquare,
  Download,
} from 'lucide-react';
import { quotationService } from '../services/quotationService';
import type { Quotation } from '../types/quotation';
import { Label } from '../components/ui/label';
import { Button } from '../components/ui/button';

export const QuotationDetailsPage: React.FC = () => {
  const { quotation_id } = useParams<{ quotation_id: string }>();

  const [quotation, setQuotation] = useState<Quotation | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isExecuting, setIsExecuting] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  const [actionError, setActionError] = useState<string | null>(null);
  const [actionSuccess, setActionSuccess] = useState<string | null>(null);
  const [isDownloadingPdf, setIsDownloadingPdf] = useState<boolean>(false);

  // Workflow Reason Modal State
  const [reasonModalAction, setReasonModalAction] = useState<'reject' | 'cancel' | null>(null);
  const [reasonInput, setReasonInput] = useState<string>('');

  // PDF Download Handler
  const handleDownloadPdf = async () => {
    if (!quotation_id || !quotation) return;
    setIsDownloadingPdf(true);
    setActionError(null);

    try {
      const blob = await quotationService.downloadQuotationPdf(quotation_id);
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      const safeFilename = `${quotation.quotation_number || 'quotation'}.pdf`;
      link.setAttribute('download', safeFilename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        setActionError(err.response?.data?.detail || 'Failed to download quotation PDF.');
      } else {
        setActionError('An error occurred while downloading quotation PDF.');
      }
    } finally {
      setIsDownloadingPdf(false);
    }
  };

  // Fetch quotation details
  const fetchQuotationData = useCallback(async () => {
    if (!quotation_id) {
      setError('Invalid quotation ID.');
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      const data = await quotationService.getQuotation(quotation_id);
      setQuotation(data);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 404) {
        setError('Quotation not found or access denied.');
      } else {
        setError('Unable to load quotation details. Please check your connection and try again.');
      }
    } finally {
      setIsLoading(false);
    }
  }, [quotation_id]);

  useEffect(() => {
    fetchQuotationData();
  }, [fetchQuotationData]);

  // Workflow Action Handlers
  const handleIssue = async () => {
    if (!quotation_id) return;
    setIsExecuting(true);
    setActionError(null);
    setActionSuccess(null);

    try {
      const updated = await quotationService.issueQuotation(quotation_id);
      setQuotation(updated);
      setActionSuccess('Quotation issued successfully.');
    } catch (err) {
      if (axios.isAxiosError(err)) {
        setActionError(err.response?.data?.detail || 'Failed to issue quotation.');
      } else {
        setActionError('An error occurred while issuing quotation.');
      }
    } finally {
      setIsExecuting(false);
    }
  };

  const handleAccept = async () => {
    if (!quotation_id) return;
    setIsExecuting(true);
    setActionError(null);
    setActionSuccess(null);

    try {
      const updated = await quotationService.acceptQuotation(quotation_id);
      setQuotation(updated);
      setActionSuccess('Quotation accepted successfully.');
    } catch (err) {
      if (axios.isAxiosError(err)) {
        setActionError(err.response?.data?.detail || 'Failed to accept quotation.');
      } else {
        setActionError('An error occurred while accepting quotation.');
      }
    } finally {
      setIsExecuting(false);
    }
  };

  const handleConfirmReasonWorkflow = async () => {
    if (!quotation_id || !reasonModalAction) return;
    setIsExecuting(true);
    setActionError(null);
    setActionSuccess(null);

    try {
      let updated: Quotation;
      if (reasonModalAction === 'reject') {
        updated = await quotationService.rejectQuotation(quotation_id, {
          reason: reasonInput.trim() || undefined,
        });
        setActionSuccess('Quotation rejected successfully.');
      } else {
        updated = await quotationService.cancelQuotation(quotation_id, {
          reason: reasonInput.trim() || undefined,
        });
        setActionSuccess('Quotation cancelled successfully.');
      }
      setQuotation(updated);
      setReasonModalAction(null);
      setReasonInput('');
    } catch (err) {
      if (axios.isAxiosError(err)) {
        setActionError(err.response?.data?.detail || `Failed to ${reasonModalAction} quotation.`);
      } else {
        setActionError(`An error occurred while updating quotation.`);
      }
    } finally {
      setIsExecuting(false);
    }
  };

  const handleExpire = async () => {
    if (!quotation_id) return;
    setIsExecuting(true);
    setActionError(null);
    setActionSuccess(null);

    try {
      const updated = await quotationService.expireQuotation(quotation_id);
      setQuotation(updated);
      setActionSuccess('Quotation expired successfully.');
    } catch (err) {
      if (axios.isAxiosError(err)) {
        setActionError(err.response?.data?.detail || 'Failed to mark quotation as expired.');
      } else {
        setActionError('An error occurred while expiring quotation.');
      }
    } finally {
      setIsExecuting(false);
    }
  };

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
  const renderStatusBadge = (statusStr: string | undefined) => {
    if (!statusStr) return null;
    switch (statusStr.toUpperCase()) {
      case 'ISSUED':
        return (
          <span className="inline-flex items-center space-x-1 px-3 py-1 rounded-full text-xs font-semibold bg-indigo-950/60 text-indigo-300 border border-indigo-800/60">
            <FileText className="w-3.5 h-3.5 text-indigo-400" />
            <span>Issued</span>
          </span>
        );
      case 'ACCEPTED':
        return (
          <span className="inline-flex items-center space-x-1 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-950/60 text-emerald-300 border border-emerald-800/60">
            <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
            <span>Accepted</span>
          </span>
        );
      case 'REJECTED':
        return (
          <span className="inline-flex items-center space-x-1 px-3 py-1 rounded-full text-xs font-semibold bg-red-950/60 text-red-300 border border-red-800/60">
            <XCircle className="w-3.5 h-3.5 text-red-400" />
            <span>Rejected</span>
          </span>
        );
      case 'EXPIRED':
        return (
          <span className="inline-flex items-center space-x-1 px-3 py-1 rounded-full text-xs font-semibold bg-orange-950/60 text-orange-300 border border-orange-800/60">
            <AlertTriangle className="w-3.5 h-3.5 text-orange-400" />
            <span>Expired</span>
          </span>
        );
      case 'CANCELLED':
        return (
          <span className="inline-flex items-center space-x-1 px-3 py-1 rounded-full text-xs font-semibold bg-slate-800 text-slate-400 border border-slate-700/80">
            <Ban className="w-3.5 h-3.5 text-slate-500" />
            <span>Cancelled</span>
          </span>
        );
      case 'DRAFT':
      default:
        return (
          <span className="inline-flex items-center space-x-1 px-3 py-1 rounded-full text-xs font-semibold bg-amber-950/60 text-amber-300 border border-amber-800/60">
            <Clock className="w-3.5 h-3.5 text-amber-400" />
            <span>Draft</span>
          </span>
        );
    }
  };

  if (isLoading) {
    return (
      <div className="space-y-6 max-w-5xl mx-auto">
        <div className="h-8 bg-slate-800/40 rounded-xl animate-pulse w-1/4" />
        <div className="h-40 bg-slate-900/60 rounded-2xl animate-pulse" />
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => (
            <div key={i} className="h-24 bg-slate-900/60 rounded-2xl animate-pulse" />
          ))}
        </div>
      </div>
    );
  }

  if (error || !quotation) {
    return (
      <div className="space-y-6 max-w-5xl mx-auto">
        <Link
          to="/quotations"
          className="inline-flex items-center space-x-2 text-sm font-medium text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Quotations</span>
        </Link>

        <div className="p-6 rounded-2xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-3">
            <AlertCircle className="w-6 h-6 text-red-400 shrink-0" />
            <span>{error || 'Quotation not found.'}</span>
          </div>
          <button
            onClick={fetchQuotationData}
            className="inline-flex items-center space-x-1.5 px-3.5 py-2 rounded-xl bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Retry</span>
          </button>
        </div>
      </div>
    );
  }

  const items = quotation.items || [];
  const status = quotation.status.toUpperCase();

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Navigation Header */}
      <div className="space-y-3">
        <Link
          to="/quotations"
          className="inline-flex items-center space-x-2 text-sm font-medium text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Quotations</span>
        </Link>

        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-3">
              <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
                Quotation {quotation.quotation_number}
              </h1>
              <span className="px-2.5 py-1 rounded-lg bg-indigo-950/80 text-indigo-300 font-mono text-xs font-bold border border-indigo-500/30">
                v{quotation.revision_number}
              </span>
            </div>
            <div className="flex flex-wrap items-center gap-4 mt-2 text-xs text-slate-400">
              <span>Issue Date: <strong className="text-slate-200">{formatDate(quotation.issue_date)}</strong></span>
              <span>•</span>
              <span>Valid Until: <strong className="text-slate-200">{formatDate(quotation.valid_until)}</strong></span>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            {renderStatusBadge(quotation.status)}

            <button
              onClick={handleDownloadPdf}
              disabled={isDownloadingPdf}
              aria-label="Download quotation PDF"
              className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-lg shadow-indigo-600/20 transition-all border border-indigo-500/30 disabled:opacity-50 cursor-pointer"
            >
              <Download className={`w-3.5 h-3.5 ${isDownloadingPdf ? 'animate-bounce' : ''}`} />
              <span>{isDownloadingPdf ? 'Downloading PDF...' : 'Download PDF'}</span>
            </button>
          </div>
        </div>
      </div>

      {/* Action Alerts */}
      {actionSuccess && (
        <div className="p-4 rounded-xl bg-emerald-950/60 border border-emerald-800/80 text-emerald-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-2.5">
            <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0" />
            <span>{actionSuccess}</span>
          </div>
          <button
            onClick={() => setActionSuccess(null)}
            className="text-xs text-emerald-400 hover:text-emerald-200 font-medium transition-colors cursor-pointer"
          >
            Dismiss
          </button>
        </div>
      )}

      {actionError && (
        <div className="p-4 rounded-xl bg-red-950/60 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-2.5">
            <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
            <span>{actionError}</span>
          </div>
          <button
            onClick={() => setActionError(null)}
            className="text-xs text-red-400 hover:text-red-200 font-medium transition-colors cursor-pointer"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Status Workflow Action Buttons Bar */}
      <div className="p-4 rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm flex flex-wrap items-center justify-between gap-3">
        <div className="text-xs font-semibold text-slate-400 uppercase tracking-wider flex items-center gap-2">
          <Clock className="w-4 h-4 text-indigo-400" />
          <span>Workflow Actions</span>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {/* DRAFT Actions */}
          {status === 'DRAFT' && (
            <>
              <button
                onClick={handleIssue}
                disabled={isExecuting}
                className="inline-flex items-center space-x-1.5 px-3.5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-lg shadow-indigo-600/20 transition-all border border-indigo-500/30 disabled:opacity-50 cursor-pointer"
              >
                <Send className="w-3.5 h-3.5" />
                <span>Issue Quotation</span>
              </button>

              <button
                onClick={() => setReasonModalAction('cancel')}
                disabled={isExecuting}
                className="inline-flex items-center space-x-1.5 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold border border-slate-700/80 transition-all disabled:opacity-50 cursor-pointer"
              >
                <Ban className="w-3.5 h-3.5 text-slate-400" />
                <span>Cancel</span>
              </button>
            </>
          )}

          {/* ISSUED Actions */}
          {status === 'ISSUED' && (
            <>
              <button
                onClick={handleAccept}
                disabled={isExecuting}
                className="inline-flex items-center space-x-1.5 px-3.5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold shadow-lg shadow-emerald-600/20 transition-all border border-emerald-500/30 disabled:opacity-50 cursor-pointer"
              >
                <CheckCircle2 className="w-3.5 h-3.5" />
                <span>Accept Quotation</span>
              </button>

              <button
                onClick={() => setReasonModalAction('reject')}
                disabled={isExecuting}
                className="inline-flex items-center space-x-1.5 px-3.5 py-2 rounded-xl bg-red-950/60 hover:bg-red-900/80 text-red-200 text-xs font-semibold border border-red-800/80 transition-all disabled:opacity-50 cursor-pointer"
              >
                <XCircle className="w-3.5 h-3.5 text-red-400" />
                <span>Reject</span>
              </button>

              <button
                onClick={() => setReasonModalAction('cancel')}
                disabled={isExecuting}
                className="inline-flex items-center space-x-1.5 px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold border border-slate-700/80 transition-all disabled:opacity-50 cursor-pointer"
              >
                <Ban className="w-3.5 h-3.5 text-slate-400" />
                <span>Cancel</span>
              </button>

              <button
                onClick={handleExpire}
                disabled={isExecuting}
                className="inline-flex items-center space-x-1.5 px-3.5 py-2 rounded-xl bg-orange-950/60 hover:bg-orange-900/80 text-orange-200 text-xs font-semibold border border-orange-800/80 transition-all disabled:opacity-50 cursor-pointer"
              >
                <AlertTriangle className="w-3.5 h-3.5 text-orange-400" />
                <span>Expire</span>
              </button>
            </>
          )}

          {/* Terminal States Notice */}
          {['ACCEPTED', 'REJECTED', 'EXPIRED', 'CANCELLED'].includes(status) && (
            <span className="text-xs text-slate-400 font-medium italic">
              Quotation is in terminal state ({status}). Workflow actions are locked.
            </span>
          )}
        </div>
      </div>

      {/* Snapshots Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Customer Snapshot Card */}
        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm space-y-3">
          <h2 className="text-xs font-bold uppercase tracking-wider text-indigo-400 flex items-center gap-2">
            <UserIcon className="w-4 h-4" />
            <span>Customer Snapshot</span>
          </h2>

          <div className="space-y-2 text-xs">
            <div className="font-semibold text-sm text-slate-100">
              {quotation.customer?.name || quotation.customer_name_snapshot || 'N/A'}
            </div>

            {quotation.customer?.email && (
              <div className="flex items-center space-x-2 text-slate-300">
                <Mail className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                <span>{quotation.customer.email}</span>
              </div>
            )}

            {quotation.customer?.phone && (
              <div className="flex items-center space-x-2 text-slate-300">
                <Phone className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                <span>{quotation.customer.phone}</span>
              </div>
            )}

            {quotation.customer?.address && (
              <div className="flex items-center space-x-2 text-slate-300">
                <MapPin className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                <span>{quotation.customer.address}</span>
              </div>
            )}
          </div>
        </div>

        {/* Building Snapshot Card */}
        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm space-y-3">
          <h2 className="text-xs font-bold uppercase tracking-wider text-indigo-400 flex items-center gap-2">
            <Building2 className="w-4 h-4" />
            <span>Building Snapshot</span>
          </h2>

          <div className="space-y-2 text-xs">
            <div className="font-semibold text-sm text-slate-100">
              {quotation.building_name_snapshot || 'N/A'}
            </div>
            <p className="text-slate-400">
              Formal pricing structure derived directly from estimate snapshot.
            </p>
          </div>
        </div>
      </div>

      {/* Financial Summary Card */}
      <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm space-y-4">
        <h2 className="text-xs font-bold uppercase tracking-wider text-indigo-400 flex items-center gap-2">
          <DollarSign className="w-4 h-4" />
          <span>Financial Summary (Backend Calculated)</span>
        </h2>

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
          <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/60 space-y-1">
            <span className="text-slate-400 text-xs font-medium">Subtotal</span>
            <p className="text-lg font-mono font-bold text-slate-200">
              {formatCurrency(quotation.subtotal)}
            </p>
          </div>

          <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/60 space-y-1">
            <span className="text-slate-400 text-xs font-medium">
              Discount ({quotation.discount_percentage}%)
            </span>
            <p className="text-lg font-mono font-bold text-emerald-400">
              -{formatCurrency(quotation.discount_amount)}
            </p>
          </div>

          <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/60 space-y-1">
            <span className="text-slate-400 text-xs font-medium">
              Tax ({quotation.tax_percentage}%)
            </span>
            <p className="text-lg font-mono font-bold text-slate-200">
              +{formatCurrency(quotation.tax_amount)}
            </p>
          </div>

          <div className="p-4 rounded-xl bg-indigo-950/40 border border-indigo-500/30 space-y-1">
            <span className="text-indigo-300 text-xs font-medium">Grand Total</span>
            <p className="text-xl font-mono font-extrabold text-indigo-300">
              {formatCurrency(quotation.final_total)}
            </p>
          </div>
        </div>
      </div>

      {/* Notes Section if available */}
      {quotation.notes && (
        <div className="p-4 rounded-xl bg-slate-950/40 border border-slate-800/60 text-xs space-y-1">
          <div className="flex items-center space-x-1.5 text-slate-400 font-semibold uppercase tracking-wider text-[10px]">
            <MessageSquare className="w-3.5 h-3.5 text-indigo-400" />
            <span>Notes & Terms</span>
          </div>
          <p className="text-slate-300 leading-relaxed">{quotation.notes}</p>
        </div>
      )}

      {/* Quotation Items Table */}
      <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm overflow-hidden">
        <div className="p-4 sm:p-5 border-b border-slate-800/80">
          <h2 className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
            Quotation Items Breakdown ({items.length})
          </h2>
        </div>

        {items.length === 0 ? (
          <div className="py-12 px-6 text-center text-xs text-slate-400">
            No item breakdown recorded for this quotation snapshot.
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-950/60 text-xs font-semibold text-slate-400 uppercase tracking-wider border-b border-slate-800/80">
                <tr>
                  <th scope="col" className="px-6 py-4">Item Type</th>
                  <th scope="col" className="px-6 py-4">Description</th>
                  <th scope="col" className="px-6 py-4 text-right">Quantity</th>
                  <th scope="col" className="px-6 py-4 text-right">Unit Price</th>
                  <th scope="col" className="px-6 py-4 text-right">Total Price</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono text-xs">
                {items.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap font-sans font-semibold text-indigo-300">
                      {item.item_type}
                    </td>
                    <td className="px-6 py-4 font-sans font-medium text-slate-200">
                      {item.description}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-slate-300">
                      {item.quantity} {item.unit}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-slate-300">
                      {formatCurrency(item.unit_price)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right font-bold text-indigo-300">
                      {formatCurrency(item.total_price)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* Workflow Action Reason Modal */}
      {reasonModalAction && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-sm">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 max-w-md w-full space-y-4 shadow-2xl">
            <h3 className="text-lg font-bold text-white capitalize">
              {reasonModalAction} Quotation
            </h3>
            <p className="text-xs text-slate-400">
              Provide an optional reason for marking this quotation as {reasonModalAction}ed.
            </p>

            <div className="space-y-2">
              <Label htmlFor="reasonInput" className="text-xs font-semibold text-slate-300">
                Reason (Optional)
              </Label>
              <textarea
                id="reasonInput"
                rows={3}
                placeholder={`Enter reason for ${reasonModalAction}ing quotation...`}
                value={reasonInput}
                onChange={(e) => setReasonInput(e.target.value)}
                disabled={isExecuting}
                className="w-full bg-slate-950/80 border border-slate-800 text-slate-200 text-sm rounded-xl p-3 focus:outline-none focus:border-indigo-500 transition-colors"
              />
            </div>

            <div className="flex items-center justify-end space-x-3 pt-2">
              <button
                onClick={() => {
                  setReasonModalAction(null);
                  setReasonInput('');
                }}
                disabled={isExecuting}
                className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold transition-colors"
              >
                Cancel
              </button>

              <Button
                onClick={handleConfirmReasonWorkflow}
                disabled={isExecuting}
                className="bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-xs"
              >
                {isExecuting ? 'Updating...' : 'Confirm'}
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
