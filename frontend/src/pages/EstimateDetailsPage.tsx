import React, { useState, useEffect, useCallback } from 'react';
import { useParams, Link } from 'react-router-dom';
import axios from 'axios';
import {
  ArrowLeft,
  Calculator,
  AlertCircle,
  CheckCircle2,
  RefreshCw,
  Clock,
  Building2,
  User as UserIcon,
  Paintbrush,
  Layers,
  Wrench,
  DollarSign,
  FileText,
} from 'lucide-react';
import { estimateService } from '../services/estimateService';
import { customerService } from '../services/customerService';
import { buildingService } from '../services/buildingService';
import type { Estimate, EstimateCalculationResponse } from '../types/estimate';
import type { Customer } from '../types/customer';
import type { Building } from '../types/building';

export const EstimateDetailsPage: React.FC = () => {
  const { estimate_id } = useParams<{ estimate_id: string }>();

  const [estimate, setEstimate] = useState<Estimate | null>(null);
  const [calculation, setCalculation] = useState<EstimateCalculationResponse | null>(null);
  const [customer, setCustomer] = useState<Customer | null>(null);
  const [building, setBuilding] = useState<Building | null>(null);

  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [isCalculating, setIsCalculating] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [calcError, setCalcError] = useState<string | null>(null);
  const [calcSuccess, setCalcSuccess] = useState<string | null>(null);

  const fetchEstimateData = useCallback(async () => {
    if (!estimate_id) {
      setError('Invalid estimate ID.');
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setError(null);

    try {
      // 1. Fetch main estimate entity
      const estimateData = await estimateService.getEstimate(estimate_id);
      setEstimate(estimateData);

      // 2. Parallel fetching for calculation snapshot, customer, and building details
      const [calcRes, custRes, buildRes] = await Promise.allSettled([
        estimateService.getEstimateCalculation(estimate_id),
        customerService.getCustomer(estimateData.customer_id),
        buildingService.getBuilding(estimateData.building_id),
      ]);

      if (calcRes.status === 'fulfilled') {
        setCalculation(calcRes.value);
      } else {
        setCalculation(null);
      }

      if (custRes.status === 'fulfilled') {
        setCustomer(custRes.value);
      }

      if (buildRes.status === 'fulfilled') {
        setBuilding(buildRes.value);
      }
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 404) {
        setError('Estimate not found or access denied.');
      } else {
        setError('Unable to load estimate details. Please check your connection and try again.');
      }
    } finally {
      setIsLoading(false);
    }
  }, [estimate_id]);

  useEffect(() => {
    fetchEstimateData();
  }, [fetchEstimateData]);

  // Handle manual calculation trigger
  const handleRecalculate = async () => {
    if (!estimate_id) return;
    setIsCalculating(true);
    setCalcError(null);
    setCalcSuccess(null);

    try {
      const result = await estimateService.calculateEstimate(estimate_id, {
        discount_percentage: calculation?.discount_percentage || 0,
        tax_percentage: calculation?.tax_percentage || 0,
      });
      setCalculation(result);
      setCalcSuccess('Estimate calculation snapshot updated successfully.');
      fetchEstimateData();
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.data?.detail) {
        setCalcError(err.response.data.detail);
      } else {
        setCalcError('Unable to recalculate estimate. Please try again.');
      }
    } finally {
      setIsCalculating(false);
    }
  };

  // Helper formatting routines
  const formatCurrency = (val: number | string | undefined | null): string => {
    if (val === undefined || val === null) return '$0.00';
    const num = typeof val === 'string' ? parseFloat(val) : val;
    if (isNaN(num)) return '$0.00';
    return `$${num.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  };

  const formatDate = (dateStr: string | undefined): string => {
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

  // Render status badge helper
  const renderStatusBadge = (statusStr: string | undefined) => {
    if (!statusStr) return null;
    switch (statusStr.toUpperCase()) {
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

  // Render Item Type Badge
  const renderItemTypeBadge = (type: string) => {
    switch (type.toUpperCase()) {
      case 'PAINT':
        return (
          <span className="inline-flex items-center space-x-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-indigo-950/80 text-indigo-300 border border-indigo-800/60">
            <Paintbrush className="w-3 h-3 text-indigo-400" />
            <span>Paint</span>
          </span>
        );
      case 'MATERIAL':
        return (
          <span className="inline-flex items-center space-x-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-emerald-950/80 text-emerald-300 border border-emerald-800/60">
            <Layers className="w-3 h-3 text-emerald-400" />
            <span>Material</span>
          </span>
        );
      case 'LABOUR':
        return (
          <span className="inline-flex items-center space-x-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-amber-950/80 text-amber-300 border border-amber-800/60">
            <Wrench className="w-3 h-3 text-amber-400" />
            <span>Labour</span>
          </span>
        );
      default:
        return (
          <span className="inline-flex items-center space-x-1 px-2 py-0.5 rounded text-[11px] font-semibold bg-slate-800 text-slate-300 border border-slate-700">
            <span>{type}</span>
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

  if (error || !estimate) {
    return (
      <div className="space-y-6 max-w-5xl mx-auto">
        <Link
          to="/estimates"
          className="inline-flex items-center space-x-2 text-sm font-medium text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Estimates</span>
        </Link>

        <div className="p-6 rounded-2xl bg-red-950/50 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-3">
            <AlertCircle className="w-6 h-6 text-red-400 shrink-0" />
            <span>{error || 'Estimate not found.'}</span>
          </div>
          <button
            onClick={fetchEstimateData}
            className="inline-flex items-center space-x-1.5 px-3.5 py-2 rounded-xl bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Retry</span>
          </button>
        </div>
      </div>
    );
  }

  // Items source: use calculation snapshot items or fallback to estimate items
  const items = calculation?.items && calculation.items.length > 0 ? calculation.items : estimate.items || [];

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Navigation Header */}
      <div className="space-y-3">
        <Link
          to="/estimates"
          className="inline-flex items-center space-x-2 text-sm font-medium text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Estimates</span>
        </Link>

        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div>
            <div className="flex items-center space-x-3">
              <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
                {estimate.title}
              </h1>
              <span className="px-2.5 py-1 rounded-lg bg-indigo-950/80 text-indigo-300 font-mono text-xs font-bold border border-indigo-500/30">
                {estimate.estimate_number}
              </span>
            </div>
            <div className="flex items-center space-x-4 mt-2 text-xs text-slate-400">
              <span className="flex items-center space-x-1">
                <UserIcon className="w-3.5 h-3.5 text-slate-500" />
                <span>Customer: </span>
                <strong className="text-slate-200">{customer?.name || estimate.customer_id}</strong>
              </span>
              <span>•</span>
              <span className="flex items-center space-x-1">
                <Building2 className="w-3.5 h-3.5 text-indigo-400" />
                <span>Building: </span>
                <strong className="text-slate-200">{building?.name || estimate.building_id}</strong>
              </span>
              <span>•</span>
              <span>Created: {formatDate(estimate.created_at)}</span>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            {renderStatusBadge(estimate.status)}

            {estimate.status === 'DRAFT' && (
              <button
                onClick={handleRecalculate}
                disabled={isCalculating}
                className="inline-flex items-center space-x-2 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold shadow-lg shadow-indigo-600/20 transition-all border border-indigo-500/30 disabled:opacity-50 cursor-pointer"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${isCalculating ? 'animate-spin' : ''}`} />
                <span>{isCalculating ? 'Calculating...' : 'Recalculate'}</span>
              </button>
            )}
          </div>
        </div>
      </div>

      {/* Recalculate Alerts */}
      {calcSuccess && (
        <div className="p-4 rounded-xl bg-emerald-950/60 border border-emerald-800/80 text-emerald-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-2.5">
            <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0" />
            <span>{calcSuccess}</span>
          </div>
          <button
            onClick={() => setCalcSuccess(null)}
            className="text-xs text-emerald-400 hover:text-emerald-200 font-medium transition-colors cursor-pointer"
          >
            Dismiss
          </button>
        </div>
      )}

      {calcError && (
        <div className="p-4 rounded-xl bg-red-950/60 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-2.5">
            <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
            <span>{calcError}</span>
          </div>
          <button
            onClick={() => setCalcError(null)}
            className="text-xs text-red-400 hover:text-red-200 font-medium transition-colors cursor-pointer"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Cost Summary Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Paint Subtotal */}
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>Paint Subtotal</span>
            <Paintbrush className="w-4 h-4 text-indigo-400" />
          </div>
          <p className="text-xl font-mono font-bold text-white">
            {formatCurrency(calculation?.paint_subtotal)}
          </p>
        </div>

        {/* Material Subtotal */}
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>Material Subtotal</span>
            <Layers className="w-4 h-4 text-emerald-400" />
          </div>
          <p className="text-xl font-mono font-bold text-white">
            {formatCurrency(calculation?.material_subtotal)}
          </p>
        </div>

        {/* Labour Subtotal */}
        <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl space-y-1">
          <div className="flex items-center justify-between text-slate-400 text-xs font-medium">
            <span>Labour Subtotal</span>
            <Wrench className="w-4 h-4 text-amber-400" />
          </div>
          <p className="text-xl font-mono font-bold text-white">
            {formatCurrency(calculation?.labour_subtotal)}
          </p>
        </div>

        {/* Grand Total */}
        <div className="p-5 rounded-2xl bg-indigo-950/40 border border-indigo-500/30 shadow-xl space-y-1">
          <div className="flex items-center justify-between text-indigo-300 text-xs font-medium">
            <span>Grand Total</span>
            <DollarSign className="w-4 h-4 text-indigo-400" />
          </div>
          <p className="text-xl font-mono font-extrabold text-indigo-300">
            {formatCurrency(calculation?.final_total || estimate.total)}
          </p>
        </div>
      </div>

      {/* Financial Breakdown Summary (Subtotal, Discount, Tax) */}
      <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl flex flex-wrap items-center justify-between gap-4 text-xs">
        <div className="flex items-center space-x-6">
          <div>
            <span className="text-slate-400 font-medium">Raw Subtotal: </span>
            <strong className="text-slate-200 font-mono">
              {formatCurrency(calculation?.subtotal || estimate.subtotal)}
            </strong>
          </div>
          <div>
            <span className="text-slate-400 font-medium">
              Discount ({calculation?.discount_percentage ?? 0}%):{' '}
            </span>
            <strong className="text-emerald-400 font-mono">
              -{formatCurrency(calculation?.discount_amount || estimate.discount)}
            </strong>
          </div>
          <div>
            <span className="text-slate-400 font-medium">
              Tax ({calculation?.tax_percentage ?? 0}%):{' '}
            </span>
            <strong className="text-slate-200 font-mono">
              +{formatCurrency(calculation?.tax_amount || estimate.tax)}
            </strong>
          </div>
        </div>

        <div className="text-right">
          <span className="text-slate-400 font-medium">Final Estimate Total: </span>
          <strong className="text-indigo-300 font-mono text-sm font-bold ml-1">
            {formatCurrency(calculation?.final_total || estimate.total)}
          </strong>
        </div>
      </div>

      {/* Notes Card if present */}
      {estimate.notes && (
        <div className="p-4 rounded-xl bg-slate-950/40 border border-slate-800/60 text-xs space-y-1">
          <span className="text-slate-400 font-semibold uppercase tracking-wider text-[10px]">
            Notes & Instructions
          </span>
          <p className="text-slate-300 leading-relaxed">{estimate.notes}</p>
        </div>
      )}

      {/* Detailed Estimate Items Table */}
      <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm overflow-hidden">
        <div className="p-4 sm:p-5 border-b border-slate-800/80 flex items-center justify-between">
          <div className="flex items-center space-x-2 text-xs font-semibold text-slate-400 uppercase tracking-wider">
            <FileText className="w-4 h-4 text-indigo-400" />
            <span>Calculation Breakdown Items ({items.length})</span>
          </div>
        </div>

        {items.length === 0 ? (
          <div className="py-12 px-6 text-center space-y-2">
            <Calculator className="w-8 h-8 text-slate-600 mx-auto" />
            <h3 className="text-sm font-semibold text-slate-300">
              No calculation snapshot items available
            </h3>
            <p className="text-xs text-slate-400">
              {estimate.status === 'DRAFT'
                ? 'Click Recalculate to generate cost snapshot breakdown items.'
                : 'No items recorded for this estimate.'}
            </p>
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
                  <th scope="col" className="px-6 py-4 text-right">Total Cost</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono text-xs">
                {items.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap font-sans">
                      {renderItemTypeBadge(item.item_type)}
                    </td>
                    <td className="px-6 py-4 font-sans font-medium text-slate-200">
                      {item.description}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right text-slate-300">
                      {item.quantity.toLocaleString('en-US', { maximumFractionDigits: 2 })} {item.unit}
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
    </div>
  );
};
