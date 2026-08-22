import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, useParams, Link } from 'react-router-dom';
import { ArrowLeft, UserCheck, AlertCircle, CheckCircle2, RefreshCw } from 'lucide-react';
import axios from 'axios';
import { customerService } from '../services/customerService';
import { Label } from '../components/ui/label';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';

export const EditCustomerPage: React.FC = () => {
  const navigate = useNavigate();
  const { customer_id } = useParams<{ customer_id: string }>();

  const [formData, setFormData] = useState({
    name: '',
    phone: '',
    email: '',
    address: '',
    notes: '',
  });

  const [isFetching, setIsFetching] = useState<boolean>(true);
  const [fetchError, setFetchError] = useState<string | null>(null);
  const [errors, setErrors] = useState<{ [key: string]: string }>({});
  const [generalError, setGeneralError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);

  // Fetch initial customer details
  const fetchCustomer = useCallback(async () => {
    if (!customer_id) {
      setFetchError('Invalid customer ID');
      setIsFetching(false);
      return;
    }

    setIsFetching(true);
    setFetchError(null);

    try {
      const data = await customerService.getCustomer(customer_id);
      setFormData({
        name: data.name || '',
        phone: data.phone || '',
        email: data.email || '',
        address: data.address || '',
        notes: data.notes || '',
      });
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 404) {
        setFetchError('Customer not found.');
      } else {
        setFetchError('Unable to load customer information. Please try again.');
      }
    } finally {
      setIsFetching(false);
    }
  }, [customer_id]);

  useEffect(() => {
    fetchCustomer();
  }, [fetchCustomer]);

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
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
      newErrors.name = 'Full Name is required';
    } else if (trimmedName.length > 255) {
      newErrors.name = 'Full Name cannot exceed 255 characters';
    }

    if (formData.phone.trim().length > 50) {
      newErrors.phone = 'Phone Number cannot exceed 50 characters';
    }

    const trimmedEmail = formData.email.trim();
    if (trimmedEmail) {
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmedEmail)) {
        newErrors.email = 'Please enter a valid email address';
      }
    }

    if (formData.address.trim().length > 500) {
      newErrors.address = 'Address cannot exceed 500 characters';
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

    if (!customer_id || !validate()) return;

    setIsSubmitting(true);

    try {
      await customerService.updateCustomer(customer_id, {
        name: formData.name.trim(),
        phone: formData.phone.trim() || undefined,
        email: formData.email.trim() || undefined,
        address: formData.address.trim() || undefined,
        notes: formData.notes.trim() || undefined,
      });

      setSuccessMessage('Customer updated successfully! Returning to customers list...');
      setTimeout(() => {
        navigate('/customers');
      }, 1000);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 404) {
          setGeneralError('Customer not found. It may have been removed.');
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
            setGeneralError('Invalid customer details provided.');
          }
        } else {
          setGeneralError('Unable to update customer. Please try again.');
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
          to="/customers"
          className="inline-flex items-center space-x-2 text-sm font-medium text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Customers</span>
        </Link>

        <div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight flex items-center gap-2.5">
            <UserCheck className="w-7 h-7 text-indigo-400" />
            <span>Edit Customer</span>
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            Update customer contact details and preferences.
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
              onClick={fetchCustomer}
              className="inline-flex items-center space-x-1.5 px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-semibold border border-slate-700 transition-colors cursor-pointer"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Retry</span>
            </button>
            <Link
              to="/customers"
              className="inline-flex items-center space-x-1.5 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold transition-colors"
            >
              <span>Back to Customers</span>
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
            {/* Full Name */}
            <div className="space-y-2">
              <Label htmlFor="name">
                Full Name <span className="text-red-400">*</span>
              </Label>
              <Input
                id="name"
                name="name"
                type="text"
                required
                value={formData.name}
                onChange={handleChange}
                placeholder="e.g. Rajesh Kumar"
                className={errors.name ? 'border-red-500/80 focus:ring-red-500' : ''}
              />
              {errors.name && (
                <p className="text-xs text-red-400 font-medium">{errors.name}</p>
              )}
            </div>

            {/* Two Column Row: Phone and Email */}
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <div className="space-y-2">
                <Label htmlFor="phone">
                  Phone Number <span className="text-slate-500 text-xs">(Optional)</span>
                </Label>
                <Input
                  id="phone"
                  name="phone"
                  type="tel"
                  value={formData.phone}
                  onChange={handleChange}
                  placeholder="e.g. +91 98765 43210"
                  className={errors.phone ? 'border-red-500/80 focus:ring-red-500' : ''}
                />
                {errors.phone && (
                  <p className="text-xs text-red-400 font-medium">{errors.phone}</p>
                )}
              </div>

              <div className="space-y-2">
                <Label htmlFor="email">
                  Email Address <span className="text-slate-500 text-xs">(Optional)</span>
                </Label>
                <Input
                  id="email"
                  name="email"
                  type="email"
                  value={formData.email}
                  onChange={handleChange}
                  placeholder="e.g. rajesh@example.com"
                  className={errors.email ? 'border-red-500/80 focus:ring-red-500' : ''}
                />
                {errors.email && (
                  <p className="text-xs text-red-400 font-medium">{errors.email}</p>
                )}
              </div>
            </div>

            {/* Address */}
            <div className="space-y-2">
              <Label htmlFor="address">
                Address <span className="text-slate-500 text-xs">(Optional)</span>
              </Label>
              <textarea
                id="address"
                name="address"
                rows={3}
                value={formData.address}
                onChange={handleChange}
                placeholder="e.g. 123 Main Street, Bengaluru"
                className={`w-full rounded-lg border border-slate-700 bg-slate-900/80 px-3 py-2 text-sm text-slate-100 placeholder:text-slate-500 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-transparent transition-colors ${
                  errors.address ? 'border-red-500/80 focus:ring-red-500' : ''
                }`}
              />
              {errors.address && (
                <p className="text-xs text-red-400 font-medium">{errors.address}</p>
              )}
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
                placeholder="e.g. Preferred premium finish, site visit scheduled for Monday"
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
                onClick={() => navigate('/customers')}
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
