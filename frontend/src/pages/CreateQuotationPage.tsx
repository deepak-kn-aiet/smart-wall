import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import axios from 'axios';
import {
  ArrowLeft,
  FileText,
  AlertCircle,
  RefreshCw,
  Building2,
  User as UserIcon,
  Calendar,
  CheckCircle2,
} from 'lucide-react';
import { quotationService } from '../services/quotationService';
import { estimateService } from '../services/estimateService';
import { customerService } from '../services/customerService';
import { buildingService } from '../services/buildingService';

import type { Estimate } from '../types/estimate';
import { Label } from '../components/ui/label';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';

export const CreateQuotationPage: React.FC = () => {
  const navigate = useNavigate();

  const [estimates, setEstimates] = useState<Estimate[]>([]);
  const [customerMap, setCustomerMap] = useState<{ [id: string]: string }>({});
  const [buildingMap, setBuildingMap] = useState<{ [id: string]: string }>({});

  const [formData, setFormData] = useState({
    estimate_id: '',
    valid_until: '',
    notes: '',
  });

  const [isLoadingEstimates, setIsLoadingEstimates] = useState<boolean>(true);
  const [errors, setErrors] = useState<{ [key: string]: string }>({});
  const [generalError, setGeneralError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);

  // Fetch finalized estimates and lookups
  const fetchEligibleEstimates = useCallback(async () => {
    setIsLoadingEstimates(true);
    setGeneralError(null);

    try {
      const [estRes, custRes, buildRes] = await Promise.all([
        estimateService.getEstimates({ status: 'FINALIZED', limit: 100 }),
        customerService.getCustomers({ limit: 100 }).catch(() => ({ items: [] })),
        buildingService.getBuildings({ limit: 100 }).catch(() => ({ items: [] })),
      ]);

      const finalized = estRes.items || [];
      setEstimates(finalized);

      const cMap: { [id: string]: string } = {};
      custRes.items.forEach((c) => {
        cMap[c.id] = c.name;
      });
      setCustomerMap(cMap);

      const bMap: { [id: string]: string } = {};
      buildRes.items.forEach((b) => {
        bMap[b.id] = b.name;
      });
      setBuildingMap(bMap);

      if (finalized.length > 0) {
        setFormData((prev) => ({ ...prev, estimate_id: finalized[0].id }));
      }
    } catch {
      setGeneralError('Unable to load finalized estimates. Please try again.');
    } finally {
      setIsLoadingEstimates(false);
    }
  }, []);

  useEffect(() => {
    fetchEligibleEstimates();
  }, [fetchEligibleEstimates]);

  // Selected Estimate Snapshot Object
  const selectedEstimate = estimates.find((e) => e.id === formData.estimate_id);

  // Form Change Handler
  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: '' }));
    }
  };

  // Validation
  const validate = (): boolean => {
    const newErrors: { [key: string]: string } = {};

    if (!formData.estimate_id) {
      newErrors.estimate_id = 'Please select a finalized estimate';
    }

    if (formData.valid_until) {
      const todayStr = new Date().toISOString().split('T')[0];
      if (formData.valid_until < todayStr) {
        newErrors.valid_until = 'Valid until date must be on or after today';
      }
    }

    if (formData.notes.trim().length > 2000) {
      newErrors.notes = 'Notes cannot exceed 2000 characters';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  // Submit Handler
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setGeneralError(null);

    if (!validate()) return;

    setIsSubmitting(true);

    try {
      await quotationService.createQuotation({
        estimate_id: formData.estimate_id,
        valid_until: formData.valid_until || undefined,
        notes: formData.notes.trim() || undefined,
      });

      // Navigate to quotations list on success
      navigate('/quotations');
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 409) {
          setGeneralError('A formal quotation has already been generated for this estimate.');
        } else if (err.response?.status === 400 || err.response?.status === 422) {
          setGeneralError(
            err.response.data?.detail || 'Validation error. Please verify input fields and try again.'
          );
        } else {
          setGeneralError('Failed to create quotation. Please try again.');
        }
      } else {
        setGeneralError('An unexpected error occurred. Please try again.');
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  // Formatting currency helper
  const formatCurrency = (val: number | string | undefined | null): string => {
    if (val === undefined || val === null) return '$0.00';
    const num = typeof val === 'string' ? parseFloat(val) : val;
    if (isNaN(num)) return '$0.00';
    return `$${num.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      {/* Top Header */}
      <div className="space-y-3">
        <Link
          to="/quotations"
          className="inline-flex items-center space-x-2 text-sm font-medium text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Quotations</span>
        </Link>

        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight flex items-center gap-2.5">
            <FileText className="w-7 h-7 text-indigo-400" />
            <span>Create New Quotation</span>
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Generate a formal price quotation snapshot from a finalized cost estimate.
          </p>
        </div>
      </div>

      {/* Main Card */}
      <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm p-6 sm:p-8 space-y-6">
        {/* General Error Alert */}
        {generalError && (
          <div className="p-4 rounded-xl bg-red-950/60 border border-red-800/80 text-red-200 text-sm flex items-center space-x-3">
            <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
            <span>{generalError}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Estimate Selection */}
          <div className="space-y-4">
            <h2 className="text-sm font-bold uppercase tracking-wider text-indigo-400 flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4" />
              <span>1. Select Finalized Estimate</span>
            </h2>

            <div className="space-y-2">
              <Label htmlFor="estimate_id" className="text-xs font-semibold text-slate-300">
                Finalized Estimate <span className="text-red-400">*</span>
              </Label>
              {isLoadingEstimates ? (
                <div className="h-10 bg-slate-800/50 rounded-xl animate-pulse" />
              ) : estimates.length === 0 ? (
                <div className="p-4 rounded-xl bg-amber-950/50 border border-amber-800/60 text-amber-300 text-xs space-y-2">
                  <p>No finalized estimates available. Quotations can only be generated from finalized estimates.</p>
                  <Link
                    to="/estimates"
                    className="inline-block underline font-semibold text-amber-200 hover:text-white"
                  >
                    Go to Estimates to create or finalize an estimate
                  </Link>
                </div>
              ) : (
                <select
                  id="estimate_id"
                  name="estimate_id"
                  value={formData.estimate_id}
                  onChange={handleChange}
                  disabled={isSubmitting}
                  className="w-full bg-slate-950/80 border border-slate-800 text-slate-200 text-sm rounded-xl px-3 py-2.5 focus:outline-none focus:border-indigo-500 transition-colors"
                >
                  <option value="">Select an Estimate</option>
                  {estimates.map((e) => (
                    <option key={e.id} value={e.id}>
                      [{e.estimate_number}] {e.title} — {formatCurrency(e.total)}
                    </option>
                  ))}
                </select>
              )}
              {errors.estimate_id && <p className="text-xs text-red-400">{errors.estimate_id}</p>}
            </div>
          </div>

          {/* Selected Estimate Snapshot Preview */}
          {selectedEstimate && (
            <div className="p-5 rounded-xl bg-slate-950/40 border border-slate-800/60 space-y-3">
              <div className="flex items-center justify-between text-xs font-semibold text-indigo-400 uppercase tracking-wider">
                <span>Selected Estimate Details</span>
                <span className="font-mono text-slate-400">{selectedEstimate.estimate_number}</span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                <div className="flex items-center space-x-2 text-slate-300">
                  <UserIcon className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                  <span>Customer: </span>
                  <strong className="text-slate-200 font-semibold">
                    {customerMap[selectedEstimate.customer_id] || selectedEstimate.customer_id}
                  </strong>
                </div>

                <div className="flex items-center space-x-2 text-slate-300">
                  <Building2 className="w-3.5 h-3.5 text-indigo-400 shrink-0" />
                  <span>Building: </span>
                  <strong className="text-slate-200 font-semibold">
                    {buildingMap[selectedEstimate.building_id] || selectedEstimate.building_id}
                  </strong>
                </div>
              </div>

              <div className="pt-3 border-t border-slate-800/60 flex flex-wrap items-center justify-between gap-4 text-xs font-mono">
                <div>
                  <span className="text-slate-400">Subtotal: </span>
                  <span className="text-slate-200 font-semibold">{formatCurrency(selectedEstimate.subtotal)}</span>
                </div>
                <div>
                  <span className="text-slate-400">Discount: </span>
                  <span className="text-emerald-400 font-semibold">-{formatCurrency(selectedEstimate.discount)}</span>
                </div>
                <div>
                  <span className="text-slate-400">Tax: </span>
                  <span className="text-slate-200 font-semibold">+{formatCurrency(selectedEstimate.tax)}</span>
                </div>
                <div>
                  <span className="text-indigo-400 font-bold">Grand Total: </span>
                  <strong className="text-indigo-300 font-bold text-sm">{formatCurrency(selectedEstimate.total)}</strong>
                </div>
              </div>
            </div>
          )}

          {/* Quotation Terms & Dates */}
          <div className="space-y-4 pt-2 border-t border-slate-800/80">
            <h2 className="text-sm font-bold uppercase tracking-wider text-indigo-400 flex items-center gap-2">
              <Calendar className="w-4 h-4" />
              <span>2. Validity & Notes</span>
            </h2>

            <div className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="valid_until" className="text-xs font-semibold text-slate-300">
                  Valid Until Date (Optional)
                </Label>
                <Input
                  id="valid_until"
                  name="valid_until"
                  type="date"
                  value={formData.valid_until}
                  onChange={handleChange}
                  disabled={isSubmitting}
                  className="bg-slate-950/80 border-slate-800 text-slate-200"
                />
                {errors.valid_until && <p className="text-xs text-red-400">{errors.valid_until}</p>}
              </div>

              <div className="space-y-2">
                <Label htmlFor="notes" className="text-xs font-semibold text-slate-300">
                  Notes & Terms (Optional)
                </Label>
                <textarea
                  id="notes"
                  name="notes"
                  rows={3}
                  placeholder="Add optional notes, payment terms, or conditions for this quotation..."
                  value={formData.notes}
                  onChange={handleChange}
                  disabled={isSubmitting}
                  className="w-full bg-slate-950/80 border border-slate-800 text-slate-200 text-sm rounded-xl p-3 focus:outline-none focus:border-indigo-500 transition-colors"
                />
                {errors.notes && <p className="text-xs text-red-400">{errors.notes}</p>}
              </div>
            </div>
          </div>

          {/* Submit & Navigation Footer */}
          <div className="pt-6 border-t border-slate-800/80 flex items-center justify-end space-x-4">
            <Link
              to="/quotations"
              className="px-4 py-2.5 rounded-xl border border-slate-700/80 bg-slate-800 hover:bg-slate-700 text-slate-200 text-sm font-semibold transition-colors"
            >
              Cancel
            </Link>

            <Button
              type="submit"
              disabled={isSubmitting || estimates.length === 0}
              className="bg-indigo-600 hover:bg-indigo-500 text-white font-semibold shadow-lg shadow-indigo-600/20 disabled:opacity-50"
            >
              {isSubmitting ? (
                <span className="flex items-center space-x-2">
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>Creating Quotation...</span>
                </span>
              ) : (
                <span>Create Quotation Draft</span>
              )}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
};
