import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import axios from 'axios';
import {
  ArrowLeft,
  Calculator,
  AlertCircle,
  RefreshCw,
  User as UserIcon,
  DoorOpen,
  Paintbrush,
  Layers,
  Wrench,
} from 'lucide-react';
import { estimateService } from '../services/estimateService';
import { customerService } from '../services/customerService';
import { buildingService } from '../services/buildingService';
import { roomService } from '../services/roomService';
import { paintService } from '../services/paintService';
import { materialService } from '../services/materialService';
import { labourService } from '../services/labourService';

import type { Customer } from '../types/customer';
import type { Building } from '../types/building';
import type { Room } from '../types/room';
import type { PaintProduct } from '../types/paint';
import type { Material } from '../types/material';
import type { LabourRate } from '../types/labour';
import type { EstimateCalculateRequest } from '../types/estimate';

import { Label } from '../components/ui/label';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';

export const CreateEstimatePage: React.FC = () => {
  const navigate = useNavigate();

  // Entity Lists
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [buildings, setBuildings] = useState<Building[]>([]);
  const [rooms, setRooms] = useState<Room[]>([]);

  // Catalog Selections
  const [paintProducts, setPaintProducts] = useState<PaintProduct[]>([]);
  const [materials, setMaterials] = useState<Material[]>([]);
  const [labourRates, setLabourRates] = useState<LabourRate[]>([]);

  // Form State
  const [formData, setFormData] = useState({
    customer_id: '',
    building_id: '',
    title: '',
    notes: '',
    paint_product_id: '',
    material_id: '',
    labour_rate_id: '',
    discount_percentage: 0,
    tax_percentage: 0,
  });

  // UI & Loading States
  const [isLoadingCustomers, setIsLoadingCustomers] = useState<boolean>(true);
  const [isLoadingBuildings, setIsLoadingBuildings] = useState<boolean>(false);
  const [isLoadingRooms, setIsLoadingRooms] = useState<boolean>(false);
  const [isLoadingCatalogs, setIsLoadingCatalogs] = useState<boolean>(false);

  const [errors, setErrors] = useState<{ [key: string]: string }>({});
  const [generalError, setGeneralError] = useState<string | null>(null);
  const [statusText, setStatusText] = useState<string>('');
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);

  // Fetch initial customer list and catalog options
  const fetchInitialData = useCallback(async () => {
    setIsLoadingCustomers(true);
    setIsLoadingCatalogs(true);
    try {
      const [custRes, paintsRes, matsRes, ratesRes] = await Promise.all([
        customerService.getCustomers({ limit: 100 }),
        paintService.getPaintProducts({ limit: 100 }).catch(() => ({ items: [] })),
        materialService.getMaterials({ limit: 100 }).catch(() => ({ items: [] })),
        labourService.getLabourRates({ limit: 100 }).catch(() => ({ items: [] })),
      ]);

      setCustomers(custRes.items);
      setPaintProducts(paintsRes.items || []);
      setMaterials(matsRes.items || []);
      setLabourRates(ratesRes.items || []);

      if (custRes.items.length > 0) {
        const initialCustId = custRes.items[0].id;
        setFormData((prev) => ({ ...prev, customer_id: initialCustId }));
      }
    } catch {
      setGeneralError('Unable to load initial form data. Please refresh and try again.');
    } finally {
      setIsLoadingCustomers(false);
      setIsLoadingCatalogs(false);
    }
  }, []);

  useEffect(() => {
    fetchInitialData();
  }, [fetchInitialData]);

  // Fetch buildings when selected customer changes
  const fetchBuildingsForCustomer = useCallback(async (customerId: string) => {
    if (!customerId) {
      setBuildings([]);
      setRooms([]);
      setFormData((prev) => ({ ...prev, building_id: '' }));
      return;
    }

    setIsLoadingBuildings(true);
    try {
      const data = await buildingService.getBuildings({ customer_id: customerId, limit: 100 });
      setBuildings(data.items);
      if (data.items.length > 0) {
        const firstBuildingId = data.items[0].id;
        setFormData((prev) => ({ ...prev, building_id: firstBuildingId }));
      } else {
        setBuildings([]);
        setRooms([]);
        setFormData((prev) => ({ ...prev, building_id: '' }));
      }
    } catch {
      setGeneralError('Unable to load buildings for selected customer.');
    } finally {
      setIsLoadingBuildings(false);
    }
  }, []);

  useEffect(() => {
    if (formData.customer_id) {
      fetchBuildingsForCustomer(formData.customer_id);
    }
  }, [formData.customer_id, fetchBuildingsForCustomer]);

  // Fetch rooms when selected building changes
  const fetchRoomsForBuilding = useCallback(async (buildingId: string) => {
    if (!buildingId) {
      setRooms([]);
      return;
    }

    setIsLoadingRooms(true);
    try {
      const data = await roomService.getRooms(buildingId);
      setRooms(data.items);
    } catch {
      setRooms([]);
    } finally {
      setIsLoadingRooms(false);
    }
  }, []);

  useEffect(() => {
    if (formData.building_id) {
      fetchRoomsForBuilding(formData.building_id);
    } else {
      setRooms([]);
    }
  }, [formData.building_id, fetchRoomsForBuilding]);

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

    if (!formData.customer_id) {
      newErrors.customer_id = 'Please select a customer';
    }

    if (!formData.building_id) {
      newErrors.building_id = 'Please select a building';
    }

    const trimmedTitle = formData.title.trim();
    if (!trimmedTitle) {
      newErrors.title = 'Estimate title is required';
    } else if (trimmedTitle.length > 255) {
      newErrors.title = 'Title cannot exceed 255 characters';
    }

    const discount = Number(formData.discount_percentage);
    if (isNaN(discount) || discount < 0 || discount > 100) {
      newErrors.discount_percentage = 'Discount must be between 0% and 100%';
    }

    const tax = Number(formData.tax_percentage);
    if (isNaN(tax) || tax < 0 || tax > 100) {
      newErrors.tax_percentage = 'Tax must be between 0% and 100%';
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
    setStatusText('Creating estimate...');

    try {
      // 1. Create draft estimate entity
      const newEstimate = await estimateService.createEstimate({
        customer_id: formData.customer_id,
        building_id: formData.building_id,
        title: formData.title.trim(),
        notes: formData.notes.trim() || undefined,
      });

      // 2. Build calculation payload if catalog choices were selected
      const calcPayload: EstimateCalculateRequest = {
        paint: formData.paint_product_id ? [{ paint_product_id: formData.paint_product_id }] : [],
        materials: formData.material_id ? [{ material_id: formData.material_id }] : [],
        labour: formData.labour_rate_id ? [{ labour_rate_id: formData.labour_rate_id }] : [],
        discount_percentage: Number(formData.discount_percentage) || 0.0,
        tax_percentage: Number(formData.tax_percentage) || 0.0,
      };

      setStatusText('Calculating cost snapshot...');
      await estimateService.calculateEstimate(newEstimate.id, calcPayload);

      // Redirect on full success
      navigate('/estimates');
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 422) {
          setGeneralError('Validation error. Please verify your inputs and try again.');
        } else if (err.response?.data?.detail) {
          setGeneralError(err.response.data.detail);
        } else {
          setGeneralError('Failed to create or calculate estimate. Please try again.');
        }
      } else {
        setGeneralError('An unexpected error occurred. Please try again.');
      }
    } finally {
      setIsSubmitting(false);
      setStatusText('');
    }
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      {/* Top Header */}
      <div className="space-y-3">
        <Link
          to="/estimates"
          className="inline-flex items-center space-x-2 text-sm font-medium text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Estimates</span>
        </Link>

        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight flex items-center gap-2.5">
            <Calculator className="w-7 h-7 text-indigo-400" />
            <span>Create New Estimate</span>
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Configure customer building requirements and run backend cost calculation.
          </p>
        </div>
      </div>

      {/* Main Card */}
      <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm p-6 sm:p-8 space-y-6">
        {/* Error Alert */}
        {generalError && (
          <div className="p-4 rounded-xl bg-red-950/60 border border-red-800/80 text-red-200 text-sm flex items-center space-x-3">
            <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
            <span>{generalError}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-6">
          {/* Step 1: Customer & Building Selection */}
          <div className="space-y-4">
            <h2 className="text-sm font-bold uppercase tracking-wider text-indigo-400 flex items-center gap-2">
              <UserIcon className="w-4 h-4" />
              <span>1. Customer & Building Selection</span>
            </h2>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Customer Selection */}
              <div className="space-y-2">
                <Label htmlFor="customer_id" className="text-xs font-semibold text-slate-300">
                  Customer <span className="text-red-400">*</span>
                </Label>
                {isLoadingCustomers ? (
                  <div className="h-10 bg-slate-800/50 rounded-xl animate-pulse" />
                ) : (
                  <select
                    id="customer_id"
                    name="customer_id"
                    value={formData.customer_id}
                    onChange={handleChange}
                    disabled={isSubmitting}
                    className="w-full bg-slate-950/80 border border-slate-800 text-slate-200 text-sm rounded-xl px-3 py-2.5 focus:outline-none focus:border-indigo-500 transition-colors"
                  >
                    <option value="">Select a Customer</option>
                    {customers.map((c) => (
                      <option key={c.id} value={c.id}>
                        {c.name}
                      </option>
                    ))}
                  </select>
                )}
                {errors.customer_id && (
                  <p className="text-xs text-red-400">{errors.customer_id}</p>
                )}
              </div>

              {/* Building Selection */}
              <div className="space-y-2">
                <Label htmlFor="building_id" className="text-xs font-semibold text-slate-300">
                  Building <span className="text-red-400">*</span>
                </Label>
                {isLoadingBuildings ? (
                  <div className="h-10 bg-slate-800/50 rounded-xl animate-pulse" />
                ) : (
                  <select
                    id="building_id"
                    name="building_id"
                    value={formData.building_id}
                    onChange={handleChange}
                    disabled={isSubmitting || !formData.customer_id || buildings.length === 0}
                    className="w-full bg-slate-950/80 border border-slate-800 text-slate-200 text-sm rounded-xl px-3 py-2.5 focus:outline-none focus:border-indigo-500 transition-colors disabled:opacity-50"
                  >
                    <option value="">
                      {buildings.length === 0
                        ? 'No buildings found for customer'
                        : 'Select a Building'}
                    </option>
                    {buildings.map((b) => (
                      <option key={b.id} value={b.id}>
                        {b.name} ({b.building_type})
                      </option>
                    ))}
                  </select>
                )}
                {errors.building_id && (
                  <p className="text-xs text-red-400">{errors.building_id}</p>
                )}
              </div>
            </div>
          </div>

          {/* Configured Rooms Context Card */}
          {formData.building_id && (
            <div className="p-4 rounded-xl bg-slate-950/40 border border-slate-800/60 space-y-3">
              <div className="flex items-center justify-between text-xs font-semibold text-slate-300">
                <div className="flex items-center space-x-2">
                  <DoorOpen className="w-4 h-4 text-indigo-400" />
                  <span>Building Rooms ({rooms.length})</span>
                </div>
                <span className="text-slate-400 text-[11px]">Server-Calculated Surface Areas</span>
              </div>

              {isLoadingRooms ? (
                <div className="h-12 bg-slate-800/40 rounded-lg animate-pulse" />
              ) : rooms.length === 0 ? (
                <p className="text-xs text-amber-400">
                  No rooms configured for this building yet. You can still create an estimate draft.
                </p>
              ) : (
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs">
                  {rooms.map((r) => (
                    <div
                      key={r.id}
                      className="p-2.5 rounded-lg bg-slate-900/80 border border-slate-800/80 flex items-center justify-between"
                    >
                      <span className="font-semibold text-slate-200">{r.name}</span>
                      <span className="font-mono text-indigo-300 text-[11px]">
                        {r.total_paintable_area} sq ft
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Step 2: Basic Estimate Info */}
          <div className="space-y-4 pt-2 border-t border-slate-800/80">
            <h2 className="text-sm font-bold uppercase tracking-wider text-indigo-400 flex items-center gap-2">
              <Calculator className="w-4 h-4" />
              <span>2. Estimate Details</span>
            </h2>

            <div className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="title" className="text-xs font-semibold text-slate-300">
                  Estimate Title <span className="text-red-400">*</span>
                </Label>
                <Input
                  id="title"
                  name="title"
                  type="text"
                  placeholder="e.g. Master Painting Estimate - Interior Walls"
                  value={formData.title}
                  onChange={handleChange}
                  disabled={isSubmitting}
                  className="bg-slate-950/80 border-slate-800 text-slate-200"
                />
                {errors.title && <p className="text-xs text-red-400">{errors.title}</p>}
              </div>

              <div className="space-y-2">
                <Label htmlFor="notes" className="text-xs font-semibold text-slate-300">
                  Notes (Optional)
                </Label>
                <textarea
                  id="notes"
                  name="notes"
                  rows={3}
                  placeholder="Add optional notes or scope details for this estimate..."
                  value={formData.notes}
                  onChange={handleChange}
                  disabled={isSubmitting}
                  className="w-full bg-slate-950/80 border border-slate-800 text-slate-200 text-sm rounded-xl p-3 focus:outline-none focus:border-indigo-500 transition-colors"
                />
              </div>
            </div>
          </div>

          {/* Step 3: Catalog Selections for Calculation Snapshot */}
          <div className="space-y-4 pt-2 border-t border-slate-800/80">
            <h2 className="text-sm font-bold uppercase tracking-wider text-indigo-400 flex items-center gap-2">
              <Layers className="w-4 h-4" />
              <span>3. Optional Catalog & Calculation Selections</span>
            </h2>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              {/* Paint Product */}
              <div className="space-y-2">
                <Label htmlFor="paint_product_id" className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
                  <Paintbrush className="w-3.5 h-3.5 text-indigo-400" />
                  <span>Paint Product</span>
                </Label>
                <select
                  id="paint_product_id"
                  name="paint_product_id"
                  value={formData.paint_product_id}
                  onChange={handleChange}
                  disabled={isSubmitting || isLoadingCatalogs}
                  className="w-full bg-slate-950/80 border border-slate-800 text-slate-200 text-xs rounded-xl px-3 py-2.5 focus:outline-none focus:border-indigo-500 transition-colors"
                >
                  <option value="">None (Skip Paint)</option>
                  {paintProducts.map((p) => (
                    <option key={p.id} value={p.id}>
                      {p.name} (${p.price_per_litre}/L)
                    </option>
                  ))}
                </select>
              </div>

              {/* Material */}
              <div className="space-y-2">
                <Label htmlFor="material_id" className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
                  <Layers className="w-3.5 h-3.5 text-indigo-400" />
                  <span>Material</span>
                </Label>
                <select
                  id="material_id"
                  name="material_id"
                  value={formData.material_id}
                  onChange={handleChange}
                  disabled={isSubmitting || isLoadingCatalogs}
                  className="w-full bg-slate-950/80 border border-slate-800 text-slate-200 text-xs rounded-xl px-3 py-2.5 focus:outline-none focus:border-indigo-500 transition-colors"
                >
                  <option value="">None (Skip Material)</option>
                  {materials.map((m) => (
                    <option key={m.id} value={m.id}>
                      {m.name} (${m.price}/{m.unit})
                    </option>
                  ))}
                </select>
              </div>

              {/* Labour Rate */}
              <div className="space-y-2">
                <Label htmlFor="labour_rate_id" className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
                  <Wrench className="w-3.5 h-3.5 text-indigo-400" />
                  <span>Labour Rate</span>
                </Label>
                <select
                  id="labour_rate_id"
                  name="labour_rate_id"
                  value={formData.labour_rate_id}
                  onChange={handleChange}
                  disabled={isSubmitting || isLoadingCatalogs}
                  className="w-full bg-slate-950/80 border border-slate-800 text-slate-200 text-xs rounded-xl px-3 py-2.5 focus:outline-none focus:border-indigo-500 transition-colors"
                >
                  <option value="">None (Skip Labour)</option>
                  {labourRates.map((l) => (
                    <option key={l.id} value={l.id}>
                      {l.labour_role?.name || 'Labour'} - {l.work_type?.name || 'Work'} (${l.rate}/{l.unit})
                    </option>
                  ))}
                </select>
              </div>
            </div>

            {/* Discount & Tax */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
              <div className="space-y-2">
                <Label htmlFor="discount_percentage" className="text-xs font-semibold text-slate-300">
                  Discount Percentage (%)
                </Label>
                <Input
                  id="discount_percentage"
                  name="discount_percentage"
                  type="number"
                  step="0.1"
                  min="0"
                  max="100"
                  value={formData.discount_percentage}
                  onChange={handleChange}
                  disabled={isSubmitting}
                  className="bg-slate-950/80 border-slate-800 text-slate-200"
                />
                {errors.discount_percentage && (
                  <p className="text-xs text-red-400">{errors.discount_percentage}</p>
                )}
              </div>

              <div className="space-y-2">
                <Label htmlFor="tax_percentage" className="text-xs font-semibold text-slate-300">
                  Tax Percentage (%)
                </Label>
                <Input
                  id="tax_percentage"
                  name="tax_percentage"
                  type="number"
                  step="0.1"
                  min="0"
                  max="100"
                  value={formData.tax_percentage}
                  onChange={handleChange}
                  disabled={isSubmitting}
                  className="bg-slate-950/80 border-slate-800 text-slate-200"
                />
                {errors.tax_percentage && (
                  <p className="text-xs text-red-400">{errors.tax_percentage}</p>
                )}
              </div>
            </div>
          </div>

          {/* Submit & Navigation Footer */}
          <div className="pt-6 border-t border-slate-800/80 flex items-center justify-end space-x-4">
            <Link
              to="/estimates"
              className="px-4 py-2.5 rounded-xl border border-slate-700/80 bg-slate-800 hover:bg-slate-700 text-slate-200 text-sm font-semibold transition-colors"
            >
              Cancel
            </Link>

            <Button
              type="submit"
              disabled={isSubmitting}
              className="bg-indigo-600 hover:bg-indigo-500 text-white font-semibold shadow-lg shadow-indigo-600/20"
            >
              {isSubmitting ? (
                <span className="flex items-center space-x-2">
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  <span>{statusText || 'Processing...'}</span>
                </span>
              ) : (
                <span>Create & Calculate Estimate</span>
              )}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
};
