import React, { useState, useEffect, useCallback } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import axios from 'axios';
import {
  Users,
  Building2,
  Calculator,
  FileText,
  UserPlus,
  PlusCircle,
  FilePlus,
  AlertCircle,
  RefreshCw,
  Clock,
  ArrowRight,
  Eye,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { DashboardCard } from '../components/DashboardCard';
import { customerService } from '../services/customerService';
import { buildingService } from '../services/buildingService';
import { estimateService } from '../services/estimateService';
import { quotationService } from '../services/quotationService';

interface ActivityItem {
  id: string;
  type: 'estimate' | 'quotation';
  title: string;
  status: string;
  timestamp: string;
  link: string;
}

export const DashboardPage: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [metrics, setMetrics] = useState<{
    customers: number;
    buildings: number;
    estimates: number;
    quotations: number;
  } | null>(null);

  const [activities, setActivities] = useState<ActivityItem[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch real summary counts and recent activity items
  const fetchDashboardData = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const [custRes, buildRes, estRes, quotRes] = await Promise.all([
        customerService.getCustomers({ limit: 1 }),
        buildingService.getBuildings({ limit: 1 }),
        estimateService.getEstimates({ limit: 10 }),
        quotationService.getQuotations({ limit: 10 }),
      ]);

      setMetrics({
        customers: custRes.total,
        buildings: buildRes.total,
        estimates: estRes.total,
        quotations: quotRes.total,
      });

      const estActivities: ActivityItem[] = (estRes.items || []).map((e) => ({
        id: e.id,
        type: 'estimate',
        title: e.title,
        status: e.status,
        timestamp: e.updated_at || e.created_at || '',
        link: `/estimates/${e.id}`,
      }));

      const quotActivities: ActivityItem[] = (quotRes.items || []).map((q) => ({
        id: q.id,
        type: 'quotation',
        title: q.quotation_number,
        status: q.status,
        timestamp: q.updated_at || q.created_at || q.issue_date || '',
        link: `/quotations/${q.id}`,
      }));

      const combined = [...estActivities, ...quotActivities].sort((a, b) => {
        const timeA = a.timestamp ? new Date(a.timestamp).getTime() : 0;
        const timeB = b.timestamp ? new Date(b.timestamp).getTime() : 0;
        return timeB - timeA;
      });

      setActivities(combined.slice(0, 8));
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 401) {
        // Handled by global auth interceptor
      } else {
        setError('Unable to load dashboard data. Please check your connection and try again.');
      }
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDashboardData();
  }, [fetchDashboardData]);

  const welcomeHeading = user?.name ? `Welcome, ${user.name} 👋` : 'Welcome 👋';

  const formatDate = (dateStr: string | undefined | null): string => {
    if (!dateStr) return 'Recently';
    try {
      return new Date(dateStr).toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: 'numeric',
      });
    } catch {
      return dateStr;
    }
  };

  return (
    <div className="space-y-8">
      {/* Welcome Banner */}
      <div>
        <h2 className="text-2xl sm:text-3xl font-extrabold text-slate-100 tracking-tight">
          {welcomeHeading}
        </h2>
        <p className="text-sm text-slate-400 mt-1">
          Manage your painting projects, estimates, and quotations from one place.
        </p>
      </div>

      {/* Global Error Alert */}
      {error && (
        <div className="p-4 rounded-xl bg-red-950/60 border border-red-800/80 text-red-200 text-sm flex items-center justify-between gap-4">
          <div className="flex items-center space-x-2.5">
            <AlertCircle className="w-5 h-5 text-red-400 shrink-0" />
            <span>{error}</span>
          </div>
          <button
            onClick={fetchDashboardData}
            className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Retry</span>
          </button>
        </div>
      )}

      {/* Quick Actions */}
      <div>
        <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">
          Quick Actions
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <button
            onClick={() => navigate('/customers/new')}
            className="flex items-center justify-between p-4 rounded-xl bg-slate-900 border border-slate-800 hover:border-indigo-500/50 hover:bg-slate-850 transition-all text-left group cursor-pointer"
          >
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400 group-hover:scale-105 transition-transform">
                <UserPlus className="w-4 h-4" />
              </div>
              <span className="text-sm font-semibold text-slate-200 group-hover:text-indigo-300">
                New Customer
              </span>
            </div>
            <ArrowRight className="w-4 h-4 text-slate-500 group-hover:text-indigo-400 transition-colors" />
          </button>

          <button
            onClick={() => navigate('/estimates/new')}
            className="flex items-center justify-between p-4 rounded-xl bg-slate-900 border border-slate-800 hover:border-indigo-500/50 hover:bg-slate-850 transition-all text-left group cursor-pointer"
          >
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400 group-hover:scale-105 transition-transform">
                <PlusCircle className="w-4 h-4" />
              </div>
              <span className="text-sm font-semibold text-slate-200 group-hover:text-indigo-300">
                New Estimate
              </span>
            </div>
            <ArrowRight className="w-4 h-4 text-slate-500 group-hover:text-indigo-400 transition-colors" />
          </button>

          <button
            onClick={() => navigate('/quotations/new')}
            className="flex items-center justify-between p-4 rounded-xl bg-slate-900 border border-slate-800 hover:border-indigo-500/50 hover:bg-slate-850 transition-all text-left group cursor-pointer"
          >
            <div className="flex items-center space-x-3">
              <div className="w-8 h-8 rounded-lg bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400 group-hover:scale-105 transition-transform">
                <FilePlus className="w-4 h-4" />
              </div>
              <span className="text-sm font-semibold text-slate-200 group-hover:text-indigo-300">
                New Quotation
              </span>
            </div>
            <ArrowRight className="w-4 h-4 text-slate-500 group-hover:text-indigo-400 transition-colors" />
          </button>
        </div>
      </div>

      {/* Summary Cards Grid */}
      <div>
        <h3 className="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-3">
          Overview
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <DashboardCard
            title="Customers"
            value={isLoading ? '...' : (metrics?.customers ?? 0).toString()}
            subtitle="Registered customers"
            icon={Users}
          />
          <DashboardCard
            title="Buildings"
            value={isLoading ? '...' : (metrics?.buildings ?? 0).toString()}
            subtitle="Configured buildings"
            icon={Building2}
          />
          <DashboardCard
            title="Estimates"
            value={isLoading ? '...' : (metrics?.estimates ?? 0).toString()}
            subtitle="Calculated estimates"
            icon={Calculator}
          />
          <DashboardCard
            title="Quotations"
            value={isLoading ? '...' : (metrics?.quotations ?? 0).toString()}
            subtitle="Generated quotations"
            icon={FileText}
          />
        </div>
      </div>

      {/* Recent Activity Section */}
      <div className="bg-slate-900/60 border border-slate-800/80 rounded-2xl shadow-xl backdrop-blur-sm overflow-hidden">
        <div className="p-5 border-b border-slate-800/80 flex items-center justify-between">
          <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2">
            <Clock className="w-4 h-4 text-indigo-400" />
            <span>Recent Activity</span>
          </h3>
          <span className="text-xs text-slate-400">Recent estimates & quotations</span>
        </div>

        {/* Loading State */}
        {isLoading && (
          <div className="p-6 space-y-3">
            {[...Array(4)].map((_, i) => (
              <div key={i} className="h-12 bg-slate-800/40 rounded-xl animate-pulse" />
            ))}
          </div>
        )}

        {/* Empty Activity State */}
        {!isLoading && activities.length === 0 && (
          <div className="py-12 px-6 text-center space-y-3">
            <p className="text-sm text-slate-400">No recent estimates or quotations found.</p>
            <Link
              to="/estimates/new"
              className="inline-flex items-center space-x-1.5 text-xs font-semibold text-indigo-400 hover:text-indigo-300 transition-colors"
            >
              <span>Create your first estimate</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
          </div>
        )}

        {/* Activity Feed Table */}
        {!isLoading && activities.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-950/60 text-xs font-semibold text-slate-400 uppercase tracking-wider border-b border-slate-800/80">
                <tr>
                  <th scope="col" className="px-6 py-3.5">Type</th>
                  <th scope="col" className="px-6 py-3.5">Reference / Title</th>
                  <th scope="col" className="px-6 py-3.5">Status</th>
                  <th scope="col" className="px-6 py-3.5">Date</th>
                  <th scope="col" className="px-6 py-3.5 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 text-xs">
                {activities.map((act) => (
                  <tr key={`${act.type}-${act.id}`} className="hover:bg-slate-800/40 transition-colors">
                    <td className="px-6 py-4 whitespace-nowrap">
                      {act.type === 'estimate' ? (
                        <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full font-semibold bg-indigo-950/60 text-indigo-300 border border-indigo-800/60">
                          <Calculator className="w-3 h-3 text-indigo-400" />
                          <span>Estimate</span>
                        </span>
                      ) : (
                        <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full font-semibold bg-purple-950/60 text-purple-300 border border-purple-800/60">
                          <FileText className="w-3 h-3 text-purple-400" />
                          <span>Quotation</span>
                        </span>
                      )}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap font-medium text-slate-200">
                      {act.title}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <span className="px-2 py-0.5 rounded font-mono font-semibold bg-slate-800 text-slate-300 border border-slate-700/60 text-[10px]">
                        {act.status}
                      </span>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-400">
                      {formatDate(act.timestamp)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right font-medium">
                      <Link
                        to={act.link}
                        className="inline-flex items-center space-x-1 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700/80 transition-colors"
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
      </div>
    </div>
  );
};
