import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, useParams, Link } from 'react-router-dom';
import { ArrowLeft, Pencil, AlertCircle, CheckCircle2, RefreshCw, Users } from 'lucide-react';
import axios from 'axios';
import { buildingService } from '../services/buildingService';
import { customerService } from '../services/customerService';
import { Label } from '../components/ui/label';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';

export const EditBuildingPage: React.FC = () => {
  const navigate = useNavigate();
  const { building_id } = useParams<{ building_id: string }>();

  const [customerName, setCustomerName] = useState<string>('Loading customer...');

  const [formData, setFormData] = useState({
    name: '',
    building_type: 'RESIDENTIAL',
    number_of_floors: 1,
    notes: '',
  });

  const [isFetching, setIsFetching] = useState<boolean>(true);
  const [fetchError, setFetchError] = useState<string | null>(null);
  const [errors, setErrors] = useState<{ [key: string]: string }>({});
  const [generalError, setGeneralError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);

  // Fetch initial building details and associated customer name
  const fetchBuilding = useCallback(async () => {
    if (!building_id) {
      setFetchError('Invalid building ID.');
      setIsFetching(false);
      return;
    }

    setIsFetching(true);
    setFetchError(null);

    try {
      const data = await buildingService.getBuilding(building_id);
      setFormData({
        name: data.name || '',
        building_type: data.building_type || 'RESIDENTIAL',
        number_of_floors: data.number_of_floors || 1,
        notes: data.notes || '',
      });

      // Resolve customer name
      if (data.customer_id) {
        try {
          const custData = await customerService.getCustomers({ limit: 100 });
          const matched = custData.items.find((c) => c.id === data.customer_id);
          setCustomerName(matched ? matched.name : 'Unknown customer');
        } catch {
          setCustomerName('Unknown customer');
        }
      } else {
        setCustomerName('Unknown customer');
      }
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 404) {
        setFetchError('Building not found.');
      } else {
        setFetchError('Unable to load building information. Please try again.');
      }
    } finally {
      setIsFetching(false);
    }
  }, [building_id]);

  useEffect(() => {
    fetchBuilding();
  }, [fetchBuilding]);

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

    if (!building_id || !validate()) return;

    setIsSubmitting(true);

    try {
      await buildingService.updateBuilding(building_id, {
        name: formData.name.trim(),
        building_type: formData.building_type.trim() || undefined,
        number_of_floors: Number(formData.number_of_floors) || 1,
        notes: formData.notes.trim() || undefined,
      });

      setSuccessMessage('Building updated successfully! Returning to buildings list...');
      setTimeout(() => {
        navigate('/buildings');
      }, 1000);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 404) {
          setGeneralError('Building not found. It may have been removed.');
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
          setGeneralError('Unable to update building. Please try again.');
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
            <Pencil className="w-7 h-7 text-indigo-400" />
            <span>Edit Building</span>
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Update building details and structure specifications.
          </p>
        </div>
      </div>

      {/* Fetch Loading Skeleton State */}
      {isFetching && (
        <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 p-8 space-y-6 animate-pulse">
          <div className="h-6 bg-slate-800/60 rounded w-1/3" />
          <div className="h-10 bg-slate-800/60 rounded w-full" />
          <div className="grid grid-cols-2 gap-6">
            <div className="h-10 bg-slate-800/60 rounded w-full" />
            <div className="h-10 bg-slate-800/60 rounded w-full" />
          </div>
          <div className="h-20 bg-slate-800/60 rounded w-full" />
        </div>
      )}

      {/* Fetch Error / 404 Not Found State */}
      {!isFetching && fetchError && (
        <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 p-8 text-center space-y-4">
          <div className="w-14 h-14 rounded-2xl bg-red-950/60 border border-red-800/80 text-red-400 flex items-center justify-center mx-auto">
            <AlertCircle className="w-7 h-7" />
          </div>
          <h3 className="text-lg font-semibold text-slate-200">{fetchError}</h3>
          <div className="pt-2 flex items-center justify-center space-x-3">
            <button
              onClick={fetchBuilding}
              className="inline-flex items-center space-x-1.5 px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 transition-colors cursor-pointer"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Retry</span>
            </button>
            <Link
              to="/buildings"
              className="inline-flex items-center space-x-1.5 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold transition-colors"
            >
              <span>Back to Buildings</span>
            </Link>
          </div>
        </div>
      )}

      {/* Main Form Card */}
      {!isFetching && !fetchError && (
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
            {/* Read-Only Customer Display */}
            <div className="space-y-2">
              <Label htmlFor="customer_display">
                Associated Customer <span className="text-slate-500 text-xs">(Read-Only)</span>
              </Label>
              <div className="flex items-center space-x-2 px-3 py-2.5 rounded-lg border border-slate-800 bg-slate-950/60 text-slate-300 text-sm">
                <Users className="w-4 h-4 text-slate-500 shrink-0" />
                <span className="font-medium text-slate-200">{customerName}</span>
              </div>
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
                disabled={isSubmitting}
                className="px-6 min-w-[140px]"
              >
                {isSubmitting ? (
                  <span className="flex items-center justify-center">
                    <span className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2" />
                    Saving Changes...
                  </span>
                ) : (
                  'Save Changes'
                )}
              </Button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
