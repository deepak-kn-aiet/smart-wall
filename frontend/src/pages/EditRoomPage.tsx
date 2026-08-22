import React, { useState, useEffect, useCallback } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { ArrowLeft, DoorOpen, AlertCircle, Building2, RefreshCw } from 'lucide-react';
import axios from 'axios';
import { roomService } from '../services/roomService';
import { buildingService } from '../services/buildingService';
import type { Building } from '../types/building';
import type { RoomUpdate } from '../types/room';
import { Label } from '../components/ui/label';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';

export const EditRoomPage: React.FC = () => {
  const { building_id, room_id } = useParams<{ building_id: string; room_id: string }>();
  const navigate = useNavigate();

  const [building, setBuilding] = useState<Building | null>(null);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [loadError, setLoadError] = useState<string | null>(null);

  const [formData, setFormData] = useState({
    name: '',
    length: '',
    width: '',
    height: '',
    door_count: '0',
    window_count: '0',
    door_area: '0',
    window_area: '0',
    ceiling_required: true,
  });

  const [errors, setErrors] = useState<{ [key: string]: string }>({});
  const [generalError, setGeneralError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);

  // Fetch parent building and room details
  const fetchData = useCallback(async () => {
    if (!building_id || !room_id) {
      setLoadError('Invalid parameters.');
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setLoadError(null);

    try {
      const [buildingData, roomData] = await Promise.all([
        buildingService.getBuilding(building_id),
        roomService.getRoom(room_id),
      ]);

      if (roomData.building_id !== building_id) {
        setLoadError('Room not found or unavailable for this building.');
        setIsLoading(false);
        return;
      }

      setBuilding(buildingData);
      setFormData({
        name: roomData.name,
        length: String(roomData.length),
        width: String(roomData.width),
        height: String(roomData.height),
        door_count: String(roomData.door_count),
        window_count: String(roomData.window_count),
        door_area: String(roomData.door_area),
        window_area: String(roomData.window_area),
        ceiling_required: roomData.ceiling_required,
      });
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 404) {
        setLoadError('Room not found or unavailable.');
      } else {
        setLoadError('Unable to load room details. Please try again.');
      }
    } finally {
      setIsLoading(false);
    }
  }, [building_id, room_id]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleChange = (
    e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>
  ) => {
    const { name, value, type } = e.target;
    if (type === 'checkbox') {
      const checked = (e.target as HTMLInputElement).checked;
      setFormData((prev) => ({ ...prev, [name]: checked }));
    } else {
      setFormData((prev) => ({ ...prev, [name]: value }));
    }

    if (errors[name]) {
      setErrors((prev) => ({ ...prev, [name]: '' }));
    }
  };

  const validate = (): boolean => {
    const newErrors: { [key: string]: string } = {};

    const trimmedName = formData.name.trim();
    if (!trimmedName) {
      newErrors.name = 'Room name is required.';
    } else if (trimmedName.length > 255) {
      newErrors.name = 'Room name must be 255 characters or less.';
    }

    const lengthNum = Number(formData.length);
    if (!formData.length || isNaN(lengthNum) || lengthNum <= 0) {
      newErrors.length = 'Length must be greater than 0.';
    }

    const widthNum = Number(formData.width);
    if (!formData.width || isNaN(widthNum) || widthNum <= 0) {
      newErrors.width = 'Width must be greater than 0.';
    }

    const heightNum = Number(formData.height);
    if (!formData.height || isNaN(heightNum) || heightNum <= 0) {
      newErrors.height = 'Height must be greater than 0.';
    }

    const doorCountNum = Number(formData.door_count);
    if (isNaN(doorCountNum) || doorCountNum < 0 || !Number.isInteger(doorCountNum)) {
      newErrors.door_count = 'Door count must be a whole number greater than or equal to 0.';
    }

    const windowCountNum = Number(formData.window_count);
    if (isNaN(windowCountNum) || windowCountNum < 0 || !Number.isInteger(windowCountNum)) {
      newErrors.window_count = 'Window count must be a whole number greater than or equal to 0.';
    }

    const doorAreaNum = Number(formData.door_area);
    if (isNaN(doorAreaNum) || doorAreaNum < 0) {
      newErrors.door_area = 'Door area cannot be negative.';
    }

    const windowAreaNum = Number(formData.window_area);
    if (isNaN(windowAreaNum) || windowAreaNum < 0) {
      newErrors.window_area = 'Window area cannot be negative.';
    }

    // Client-side opening area check against gross wall area
    if (
      !isNaN(lengthNum) &&
      lengthNum > 0 &&
      !isNaN(widthNum) &&
      widthNum > 0 &&
      !isNaN(heightNum) &&
      heightNum > 0 &&
      !isNaN(doorAreaNum) &&
      doorAreaNum >= 0 &&
      !isNaN(windowAreaNum) &&
      windowAreaNum >= 0
    ) {
      const grossWallArea = 2 * (lengthNum + widthNum) * heightNum;
      const openingArea = doorAreaNum + windowAreaNum;
      if (openingArea > grossWallArea) {
        newErrors.door_area = 'Door and window area cannot exceed the total wall area.';
        newErrors.window_area = 'Door and window area cannot exceed the total wall area.';
      }
    }

    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setGeneralError(null);

    if (!room_id || !building_id) return;
    if (!validate()) return;

    setIsSubmitting(true);

    const payload: RoomUpdate = {
      name: formData.name.trim(),
      length: Number(formData.length),
      width: Number(formData.width),
      height: Number(formData.height),
      door_count: Number(formData.door_count || 0),
      window_count: Number(formData.window_count || 0),
      door_area: Number(formData.door_area || 0),
      window_area: Number(formData.window_area || 0),
      ceiling_required: formData.ceiling_required,
    };

    try {
      await roomService.updateRoom(room_id, payload);
      navigate(`/buildings/${building_id}/rooms`);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response?.status === 422) {
          const detail = err.response.data?.detail;
          if (typeof detail === 'string') {
            setGeneralError(detail);
          } else if (Array.isArray(detail)) {
            const firstMsg = detail[0]?.msg || 'Validation failed. Please check your inputs.';
            setGeneralError(firstMsg);
          } else {
            setGeneralError('Invalid dimensions or data. Please review room dimensions.');
          }
        } else if (err.response?.status === 404) {
          setGeneralError('Room not found or unavailable.');
        } else {
          setGeneralError('Unable to update room. Please try again.');
        }
      } else {
        setGeneralError('Unable to update room. Please try again.');
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Back Navigation */}
      <div>
        <Link
          to={building_id ? `/buildings/${building_id}/rooms` : '/buildings'}
          className="inline-flex items-center space-x-2 text-sm font-medium text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Back to Rooms</span>
        </Link>
      </div>

      {/* Room Loading Error State */}
      {loadError && (
        <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800 text-center space-y-4">
          <div className="w-12 h-12 rounded-xl bg-red-950/60 border border-red-800 text-red-400 flex items-center justify-center mx-auto">
            <AlertCircle className="w-6 h-6" />
          </div>
          <div className="space-y-1">
            <h3 className="text-lg font-bold text-white">Room Unavailable</h3>
            <p className="text-sm text-slate-400 max-w-md mx-auto">{loadError}</p>
          </div>
          <div className="pt-2 flex justify-center space-x-3">
            <button
              onClick={fetchData}
              className="inline-flex items-center space-x-1.5 px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-white text-xs font-semibold transition-colors"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Retry</span>
            </button>
            <Link
              to={building_id ? `/buildings/${building_id}/rooms` : '/buildings'}
              className="inline-flex items-center space-x-1.5 px-4 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white text-xs font-semibold transition-colors"
            >
              <span>Back to Rooms</span>
            </Link>
          </div>
        </div>
      )}

      {/* Initial Loading Skeleton */}
      {isLoading && !loadError && (
        <div className="p-8 rounded-2xl bg-slate-900/60 border border-slate-800/80 animate-pulse space-y-6">
          <div className="h-8 bg-slate-800/60 rounded-xl w-1/3" />
          <div className="space-y-4 pt-4">
            <div className="h-10 bg-slate-800/40 rounded-xl" />
            <div className="h-10 bg-slate-800/40 rounded-xl" />
            <div className="h-10 bg-slate-800/40 rounded-xl" />
          </div>
        </div>
      )}

      {/* Main Edit Room Form Card */}
      {!isLoading && !loadError && (
        <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm p-6 sm:p-8 space-y-6">
          {/* Header */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-800/80 pb-5">
            <div>
              <h1 className="text-2xl font-extrabold text-white tracking-tight flex items-center gap-2.5">
                <DoorOpen className="w-6 h-6 text-indigo-400" />
                <span>Edit Room</span>
              </h1>
              <p className="text-sm text-slate-400 mt-1">
                Update room dimensions and opening deductions for surface calculations.
              </p>
            </div>

            {building && (
              <div className="flex items-center space-x-3 bg-slate-950/80 border border-slate-800 rounded-xl px-3.5 py-2 text-xs shrink-0">
                <Building2 className="w-4 h-4 text-indigo-400 shrink-0" />
                <div className="flex flex-col">
                  <span className="text-slate-500 font-semibold uppercase tracking-wider text-[10px]">
                    Building Context
                  </span>
                  <span className="font-bold text-slate-200">{building.name}</span>
                </div>
              </div>
            )}
          </div>

          {/* Submission Error Banner */}
          {generalError && (
            <div className="p-4 rounded-xl bg-red-950/60 border border-red-800/80 text-red-200 text-sm flex items-center space-x-3">
              <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
              <span>{generalError}</span>
            </div>
          )}

          {/* Form Element */}
          <form onSubmit={handleSubmit} noValidate className="space-y-6">
            {/* Section 1: Room Identification */}
            <div className="space-y-2">
              <Label htmlFor="name">
                Room Name <span className="text-red-400">*</span>
              </Label>
              <Input
                id="name"
                name="name"
                type="text"
                required
                placeholder="e.g. Master Bedroom, Living Room, Kitchen"
                value={formData.name}
                onChange={handleChange}
                disabled={isSubmitting}
                maxLength={255}
                className={errors.name ? 'border-red-500/80 focus:ring-red-500' : ''}
              />
              {errors.name && (
                <p className="text-xs text-red-400 font-medium">{errors.name}</p>
              )}
            </div>

            {/* Section 2: Room Dimensions */}
            <div className="space-y-4 pt-2 border-t border-slate-800/60">
              <h2 className="text-xs font-bold uppercase tracking-wider text-indigo-400">
                2. Room Dimensions (Linear Feet / Units)
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="length">
                    Length <span className="text-red-400">*</span>
                  </Label>
                  <Input
                    id="length"
                    name="length"
                    type="number"
                    step="any"
                    required
                    placeholder="e.g. 12"
                    value={formData.length}
                    onChange={handleChange}
                    disabled={isSubmitting}
                    className={errors.length ? 'border-red-500/80 focus:ring-red-500' : ''}
                  />
                  {errors.length && (
                    <p className="text-xs text-red-400 font-medium">{errors.length}</p>
                  )}
                </div>

                <div className="space-y-2">
                  <Label htmlFor="width">
                    Width <span className="text-red-400">*</span>
                  </Label>
                  <Input
                    id="width"
                    name="width"
                    type="number"
                    step="any"
                    required
                    placeholder="e.g. 10"
                    value={formData.width}
                    onChange={handleChange}
                    disabled={isSubmitting}
                    className={errors.width ? 'border-red-500/80 focus:ring-red-500' : ''}
                  />
                  {errors.width && (
                    <p className="text-xs text-red-400 font-medium">{errors.width}</p>
                  )}
                </div>

                <div className="space-y-2">
                  <Label htmlFor="height">
                    Height <span className="text-red-400">*</span>
                  </Label>
                  <Input
                    id="height"
                    name="height"
                    type="number"
                    step="any"
                    required
                    placeholder="e.g. 9"
                    value={formData.height}
                    onChange={handleChange}
                    disabled={isSubmitting}
                    className={errors.height ? 'border-red-500/80 focus:ring-red-500' : ''}
                  />
                  {errors.height && (
                    <p className="text-xs text-red-400 font-medium">{errors.height}</p>
                  )}
                </div>
              </div>
            </div>

            {/* Section 3: Openings & Deductions */}
            <div className="space-y-4 pt-2 border-t border-slate-800/60">
              <h2 className="text-xs font-bold uppercase tracking-wider text-indigo-400">
                3. Openings & Deductions (Optional)
              </h2>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <Label htmlFor="door_count">Door Count</Label>
                  <Input
                    id="door_count"
                    name="door_count"
                    type="number"
                    step="1"
                    min="0"
                    placeholder="0"
                    value={formData.door_count}
                    onChange={handleChange}
                    disabled={isSubmitting}
                    className={errors.door_count ? 'border-red-500/80 focus:ring-red-500' : ''}
                  />
                  {errors.door_count && (
                    <p className="text-xs text-red-400 font-medium">{errors.door_count}</p>
                  )}
                </div>

                <div className="space-y-2">
                  <Label htmlFor="door_area">Door Area (sq ft)</Label>
                  <Input
                    id="door_area"
                    name="door_area"
                    type="number"
                    step="any"
                    min="0"
                    placeholder="0.0"
                    value={formData.door_area}
                    onChange={handleChange}
                    disabled={isSubmitting}
                    className={errors.door_area ? 'border-red-500/80 focus:ring-red-500' : ''}
                  />
                  {errors.door_area && (
                    <p className="text-xs text-red-400 font-medium">{errors.door_area}</p>
                  )}
                </div>

                <div className="space-y-2">
                  <Label htmlFor="window_count">Window Count</Label>
                  <Input
                    id="window_count"
                    name="window_count"
                    type="number"
                    step="1"
                    min="0"
                    placeholder="0"
                    value={formData.window_count}
                    onChange={handleChange}
                    disabled={isSubmitting}
                    className={errors.window_count ? 'border-red-500/80 focus:ring-red-500' : ''}
                  />
                  {errors.window_count && (
                    <p className="text-xs text-red-400 font-medium">{errors.window_count}</p>
                  )}
                </div>

                <div className="space-y-2">
                  <Label htmlFor="window_area">Window Area (sq ft)</Label>
                  <Input
                    id="window_area"
                    name="window_area"
                    type="number"
                    step="any"
                    min="0"
                    placeholder="0.0"
                    value={formData.window_area}
                    onChange={handleChange}
                    disabled={isSubmitting}
                    className={errors.window_area ? 'border-red-500/80 focus:ring-red-500' : ''}
                  />
                  {errors.window_area && (
                    <p className="text-xs text-red-400 font-medium">{errors.window_area}</p>
                  )}
                </div>
              </div>
            </div>

            {/* Section 4: Paint Options */}
            <div className="space-y-4 pt-2 border-t border-slate-800/60">
              <h2 className="text-xs font-bold uppercase tracking-wider text-indigo-400">
                4. Paint Settings
              </h2>
              <div className="flex items-center space-x-3 p-4 rounded-xl bg-slate-950/60 border border-slate-800">
                <input
                  id="ceiling_required"
                  name="ceiling_required"
                  type="checkbox"
                  checked={formData.ceiling_required}
                  onChange={handleChange}
                  disabled={isSubmitting}
                  className="w-4 h-4 rounded text-indigo-600 focus:ring-indigo-500 bg-slate-900 border-slate-700 cursor-pointer"
                />
                <label
                  htmlFor="ceiling_required"
                  className="text-sm font-medium text-slate-200 cursor-pointer select-none"
                >
                  Ceiling painting required
                </label>
              </div>
            </div>

            {/* Actions Bar */}
            <div className="flex items-center justify-end space-x-3 pt-6 border-t border-slate-800/80">
              <Link
                to={building_id ? `/buildings/${building_id}/rooms` : '/buildings'}
                className="px-4 py-2.5 rounded-xl border border-slate-700/80 bg-slate-800 hover:bg-slate-700 text-slate-200 text-sm font-semibold transition-colors disabled:opacity-50"
              >
                Cancel
              </Link>
              <Button
                type="submit"
                variant="default"
                disabled={isSubmitting}
                className="px-6 py-2.5 text-sm font-semibold shadow-lg shadow-indigo-600/20"
              >
                {isSubmitting ? 'Saving...' : 'Save Changes'}
              </Button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
};
