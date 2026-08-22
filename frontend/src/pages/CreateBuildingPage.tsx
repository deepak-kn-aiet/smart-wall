import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { ArrowLeft, Building2, AlertCircle, CheckCircle2, RefreshCw, UserPlus } from 'lucide-react';
import axios from 'axios';
import { buildingService } from '../services/buildingService';
import { customerService } from '../services/customerService';
import type { Customer } from '../types/customer';
import { Label } from '../components/ui/label';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';

export const CreateBuildingPage: React.FC = () => {
  const navigate = useNavigate();

  const [customers, setCustomers] = useState<Customer[]>([]);
  const [isLoadingCustomers, setIsLoadingCustomers] = useState<boolean>(true);
  const [customerError, setCustomerError] = useState<string | null>(null);

  const [formData, setFormData] = useState({
    customer_id: '',
    name: '',
    building_type: 'RESIDENTIAL',
    number_of_floors: 1,
    notes: '',
  });

  const [errors, setErrors] = useState<{ [key: string]: string }>({});
  const [generalError, setGeneralError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);

  // Fetch user's existing customers to populate customer dropdown
  const fetchCustomers = useCallback(async () => {
    setIsLoadingCustomers(true);
    setCustomerError(null);
    try {
      const data = await customerService.getCustomers({ limit: 100 });
      setCustomers(data.items);
      if (data.items.length > 0 && !formData.customer_id) {
        setFormData((prev) => ({ ...prev, customer_id: data.items[0].id }));
      }
    } catch {
      setCustomerError('Unable to load customer list. Please try again.');
    } finally {
      setIsLoadingCustomers(false);
    }
  }, [formData.customer_id]);

  useEffect(() => {
    fetchCustomers();
  }, [fetchCustomers]);

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>
  ) => {
    const { name, value } = e.target;
    setFormData((prev) => ({ ...prev, [name]: value }));
    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: '' }));
    }
  };

  const validate = (): boolean => {
    const newErrors: { [key: string]: string } = {};

    if (!formData.customer_id) {
      newErrors.customer_id = 'Please select a customer';
    }

    const trimmedName = formData.name.trim();
    if (!trimmedName) {
      newErrors.name = 'Building name is required';
    } else if (trimmedName.length > 255) {
      newErrors.name = 'Building name cannot exceed 255 characters';
    }

    if (formData.building_type.trim().length > 50) {
      newErrors.building_type = 'Building type cannot exceed 50 characters';
    }

    const floorsNum = Number(formData.number_of_floors);
    if (isNaN(floorsNum) || floorsNum < 1 || !Number.isInteger(floorsNum)) {
      newErrors.number_of_floors = 'Number of floors must be an integer of at least 1';
    }

    if (formData.notes.trim().length > 2000) {
      newErrors.notes = 'Notes cannot exceed 2000 characters';
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setGeneralError(null);
    setSuccessMessage(null);

    if (!validate()) return;

    setIsSubmitting(true);

    try {
      await buildingService.createBuilding({
        customer_id: formData.customer_id,
        name: formData.name.trim(),
        building_type: formData.building_type.trim() || undefined,
        number_of_floors: Number(formData.number_of_floors) || 1,
        notes: formData.notes.trim() || undefined,
      });

      setSuccessMessage('Building created successfully! Returning to buildings list...');
      setTimeout(() => {
        navigate('/buildings');
      }, 1000);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 404) {
          setGeneralError('Selected customer was not found or has been removed.');
        } else if (err.response?.status === 422) {
          const details = err.response.data?.detail;
          if (Array.isArray(details)) {
            const fieldErrors: { [key: string]: string } = {};
            details.forEach((item: { loc: (string | number)[]; msg: string }) => {
              const field = item.loc[item.loc.length - 1];
              if (typeof field === 'string') {
                fieldErrors[field] = item.msg;
              }
            });
            setErrors(fieldErrors);
          } else {
            setGeneralError('Invalid building details provided.');
          }
        } else {
          setGeneralError('Unable to create building. Please try again.');
        }
      } else {
        setGeneralError('An unexpected error occurred. Please try again.');
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Back Button and Header */}
      <div className="space-y-3">
        <Link
          to="/buildings"
          className="inline-flex items-center space-x-2 text-sm font-medium text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Buildings</span>
        </Link>

        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight flex items-center gap-2.5">
            <Building2 className="w-7 h-7 text-indigo-400" />
            <span>Create Building</span>
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Add a new building structure to associate with a customer.
          </p>
        </div>
      </div>

      {/* Customer Fetch Error */}
      {customerError && (
        <div className="p-4 rounded-xl bg-red-950/60 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-2.5">
            <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
            <span>{customerError}</span>
          </div>
          <button
            type="button"
            onClick={fetchCustomers}
            className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Retry</span>
          </button>
        </div>
      )}

      {/* No Customers Available Alert */}
      {!isLoadingCustomers && !customerError && customers.length === 0 && (
        <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 p-8 text-center space-y-4">
          <div className="w-14 h-14 rounded-2xl bg-indigo-600/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mx-auto">
            <UserPlus className="w-7 h-7" />
          </div>
          <div className="space-y-1">
            <h3 className="text-lg font-semibold text-slate-200">No customers available</h3>
            <p className="text-sm text-slate-400 max-w-sm mx-auto">
              A building must be associated with an existing customer. Please add a customer first.
            </p>
          </div>
          <div className="pt-2">
            <Link
              to="/customers/new"
              className="inline-flex items-center space-x-2 px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-sm font-semibold transition-colors"
            >
              <UserPlus className="w-4 h-4" />
              <span>Add Customer First</span>
            </Link>
          </div>
        </div>
      )}

      {/* Main Form Card */}
      {(!isLoadingCustomers || customers.length > 0) && customers.length > 0 && (
        <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm p-6 sm:p-8">
          {generalError && (
            <div className="mb-6 p-4 rounded-xl bg-red-950/60 border border-red-800/80 text-red-200 text-sm flex items-center space-x-3">
              <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
              <span>{generalError}</span>
            </div>
          )}

          {successMessage && (
            <div className="mb-6 p-4 rounded-xl bg-emerald-950/60 border border-emerald-800/80 text-emerald-200 text-sm flex items-center space-x-3">
              <CheckCircle2 className="w-5 h-5 text-emerald-400 shrink-0" />
              <span>{successMessage}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} noValidate className="space-y-6">
            {/* Customer Select */}
            <div className="space-y-2">
              <Label htmlFor="customer_id">
                Customer <span className="text-red-400">*</span>
              </Label>
              <select
                id="customer_id"
                name="customer_id"
                required
                value={formData.customer_id}
                onChange={handleChange}
                disabled={isLoadingCustomers || isSubmitting}
                className={`w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-colors disabled:opacity-50 ${
                  errors.customer_id ? 'border-red-500/80 focus:ring-red-500' : ''
                }`}
              >
                <option value="" disabled>
                  Select a customer...
                </option>
                {customers.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name} {c.email ? `(${c.email})` : ''}
                  </option>
                ))}
              </select>
              {errors.customer_id && (
                <p className="text-xs text-red-400 font-medium">{errors.customer_id}</p>
              )}
            </div>

            {/* Building Name */}
            <div className="space-y-2">
              <Label htmlFor="name">
                Building Name <span className="text-red-400">*</span>
              </Label>
              <Input
                id="name"
                name="name"
                type="text"
                required
                value={formData.name}
                onChange={handleChange}
                placeholder="e.g. Sunrise Apartments Block A"
                className={errors.name ? 'border-red-500/80 focus:ring-red-500' : ''}
              />
              {errors.name && (
                <p className="text-xs text-red-400 font-medium">{errors.name}</p>
              )}
            </div>

            {/* Two Column Row: Building Type and Number of Floors */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <div className="space-y-2">
                <Label htmlFor="building_type">
                  Building Type <span className="text-slate-500 text-xs">(Optional)</span>
                </Label>
                <select
                  id="building_type"
                  name="building_type"
                  value={formData.building_type}
                  onChange={handleChange}
                  className={`w-full rounded-lg border border-slate-700 bg-slate-900 px-3 py-2.5 text-sm text-slate-100 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-colors ${
                    errors.building_type ? 'border-red-500/80 focus:ring-red-500' : ''
                  }`}
                >
                  <option value="RESIDENTIAL">RESIDENTIAL</option>
                  <option value="COMMERCIAL">COMMERCIAL</option>
                  <option value="INDUSTRIAL">INDUSTRIAL</option>
                  <option value="MIXED_USE">MIXED_USE</option>
                </select>
                {errors.building_type && (
                  <p className="text-xs text-red-400 font-medium">{errors.building_type}</p>
                )}
              </div>

              <div className="space-y-2">
                <Label htmlFor="number_of_floors">
                  Number of Floors <span className="text-slate-500 text-xs">(Optional)</span>
                </Label>
                <Input
                  id="number_of_floors"
                  name="number_of_floors"
                  type="number"
                  min={1}
                  step={1}
                  value={formData.number_of_floors}
                  onChange={handleChange}
                  placeholder="1"
                  className={errors.number_of_floors ? 'border-red-500/80 focus:ring-red-500' : ''}
                />
                {errors.number_of_floors && (
                  <p className="text-xs text-red-400 font-medium">{errors.number_of_floors}</p>
                )}
              </div>
            </div>

            {/* Notes */}
            <div className="space-y-2">
              <Label htmlFor="notes">
                Notes <span className="text-slate-500 text-xs">(Optional)</span>
              </Label>
              <textarea
                id="notes"
                name="notes"
                rows={3}
                value={formData.notes}
                onChange={handleChange}
                placeholder="e.g. 3-story residential villa, exterior painting required"
                className={`w-full rounded-lg border border-slate-700 bg-slate-900/80 px-3 py-2 text-sm text-slate-100 placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-colors ${
                  errors.notes ? 'border-red-500/80 focus:ring-red-500' : ''
                }`}
              />
              {errors.notes && (
                <p className="text-xs text-red-400 font-medium">{errors.notes}</p>
              )}
            </div>

            {/* Form Actions */}
            <div className="flex items-center justify-end space-x-4 pt-4 border-t border-slate-800/80">
              <Button
                type="button"
                variant="outline"
                onClick={() => navigate('/buildings')}
                disabled={isSubmitting}
              >
                Cancel
              </Button>
              <Button
                type="submit"
                disabled={isSubmitting || customers.length === 0}
                className="px-6 min-w-[140px]"
              >
                {isSubmitting ? (
                  <span className="flex items-center justify-center">
                    <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2" />
                    Creating Building...
                  </span>
                ) : (
                  'Create Building'
                )}
              </Button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
