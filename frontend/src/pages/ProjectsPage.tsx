import React, { useState, useEffect, useCallback } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';
import {
  FolderKanban,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  AlertCircle,
  Clock,
  Building2,
  User as UserIcon,
  FileText,
} from 'lucide-react';
import { projectService } from '../services/projectService';
import { customerService } from '../services/customerService';
import { buildingService } from '../services/buildingService';
import { quotationService } from '../services/quotationService';
import type { Project } from '../types/project';

export const ProjectsPage: React.FC = () => {
  const [projects, setProjects] = useState<Project[]>([]);
  const [total, setTotal] = useState<number>(0);
  const [page, setPage] = useState<number>(1);
  const [limit] = useState<number>(20);
  const [pages, setPages] = useState<number>(1);

  const [customerMap, setCustomerMap] = useState<{ [id: string]: string }>({});
  const [buildingMap, setBuildingMap] = useState<{ [id: string]: string }>({});
  const [quotationMap, setQuotationMap] = useState<{ [id: string]: string }>({});

  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch projects list and lookup mappings
  const fetchProjects = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const [projData, custRes, buildRes, quotRes] = await Promise.all([
        projectService.getProjects({ page, limit }),
        customerService.getCustomers({ limit: 100 }).catch(() => ({ items: [] })),
        buildingService.getBuildings({ limit: 100 }).catch(() => ({ items: [] })),
        quotationService.getQuotations({ limit: 100 }).catch(() => ({ items: [] })),
      ]);

      setProjects(projData.items);
      setTotal(projData.total);
      setPages(projData.pages || 1);

      const cMap: { [id: string]: string } = {};
      (custRes.items || []).forEach((c) => {
        cMap[c.id] = c.name;
      });
      setCustomerMap(cMap);

      const bMap: { [id: string]: string } = {};
      (buildRes.items || []).forEach((b) => {
        bMap[b.id] = b.name;
      });
      setBuildingMap(bMap);

      const qMap: { [id: string]: string } = {};
      (quotRes.items || []).forEach((q) => {
        qMap[q.id] = q.quotation_number;
      });
      setQuotationMap(qMap);
    } catch (err) {
      if (axios.isAxiosError(err) && err.response?.status === 401) {
        // Handled by global auth interceptor
      } else {
        setError('Unable to load construction projects. Please check your connection and try again.');
      }
    } finally {
      setIsLoading(false);
    }
  }, [page, limit]);

  useEffect(() => {
    fetchProjects();
  }, [fetchProjects]);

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

  const renderStatusBadge = (status: string) => {
    switch (status.toUpperCase()) {
      case 'PLANNING':
      default:
        return (
          <span className="inline-flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-semibold bg-indigo-950/60 text-indigo-300 border border-indigo-800/60">
            <Clock className="w-3 h-3 text-indigo-400" />
            <span>Planning</span>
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
            <FolderKanban className="w-7 h-7 text-indigo-400" />
            <span>Construction Projects</span>
          </h1>
          <p className="text-sm text-slate-400 mt-1">
            View active construction job execution records created from accepted price quotations.
          </p>
        </div>
      </div>

      {/* Main Content Card */}
      <div className="rounded-2xl bg-slate-900/60 border border-slate-800/80 shadow-xl backdrop-blur-sm overflow-hidden">
        {/* Count Header Bar */}
        <div className="px-5 py-3 bg-slate-950/40 border-b border-slate-800/60 flex items-center justify-between text-xs text-slate-400 font-medium">
          <span>
            Showing <strong className="text-slate-200 font-semibold">{projects.length}</strong> of{' '}
            <strong className="text-slate-200 font-semibold">{total}</strong> projects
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
              onClick={fetchProjects}
              className="inline-flex items-center space-x-1.5 px-3 py-1.5 rounded-lg bg-red-900/60 hover:bg-red-800/80 text-white text-xs font-semibold transition-colors cursor-pointer"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Retry</span>
            </button>
          </div>
        )}

        {/* Loading State */}
        {isLoading && !error && (
          <div className="p-6 space-y-4">
            {[...Array(4)].map((_, i) => (
              <div
                key={i}
                className="h-14 bg-slate-800/40 rounded-xl animate-pulse flex items-center px-4 justify-between"
              >
                <div className="w-1/4 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/6 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/6 h-4 bg-slate-700/50 rounded" />
                <div className="w-1/6 h-4 bg-slate-700/50 rounded" />
              </div>
            ))}
          </div>
        )}

        {/* Empty State */}
        {!isLoading && !error && projects.length === 0 && (
          <div className="py-16 px-6 text-center space-y-3">
            <div className="w-14 h-14 rounded-2xl bg-indigo-600/10 border border-indigo-500/20 text-indigo-400 flex items-center justify-center mx-auto mb-2">
              <FolderKanban className="w-7 h-7" />
            </div>
            <h3 className="text-lg font-semibold text-slate-200">No construction projects yet</h3>
            <p className="text-sm text-slate-400 max-w-sm mx-auto">
              Projects are instantiated automatically when a formal quotation is accepted by a customer.
            </p>
          </div>
        )}

        {/* Projects Table */}
        {!isLoading && !error && projects.length > 0 && (
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-950/60 text-xs font-semibold text-slate-400 uppercase tracking-wider border-b border-slate-800/80">
                <tr>
                  <th scope="col" className="px-6 py-4">Project Name</th>
                  <th scope="col" className="px-6 py-4">Status</th>
                  <th scope="col" className="px-6 py-4">Customer</th>
                  <th scope="col" className="px-6 py-4">Building</th>
                  <th scope="col" className="px-6 py-4">Quotation #</th>
                  <th scope="col" className="px-6 py-4">Created Date</th>
                  <th scope="col" className="px-6 py-4 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 text-xs">
                {projects.map((p) => (
                  <tr key={p.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="px-6 py-4 font-semibold text-slate-100 whitespace-nowrap">
                      <Link to={`/projects/${p.id}`} className="hover:text-indigo-400 transition-colors">
                        {p.name}
                      </Link>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      {renderStatusBadge(p.status)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300">
                      <div className="flex items-center space-x-1.5">
                        <UserIcon className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                        <span>{customerMap[p.customer_id] || `${p.customer_id.substring(0, 8)}...`}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-300">
                      <div className="flex items-center space-x-1.5">
                        <Building2 className="w-3.5 h-3.5 text-indigo-400 shrink-0" />
                        <span>{buildingMap[p.building_id] || `${p.building_id.substring(0, 8)}...`}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap font-mono font-semibold text-indigo-300">
                      <div className="flex items-center space-x-1.5">
                        <FileText className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                        <span>{quotationMap[p.quotation_id] || `${p.quotation_id.substring(0, 8)}...`}</span>
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-slate-400">
                      {formatDate(p.created_at)}
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-right font-medium">
                      <Link
                        to={`/projects/${p.id}`}
                        className="inline-flex items-center space-x-1 px-2.5 py-1 rounded bg-indigo-950/60 border border-indigo-800/60 text-indigo-300 hover:bg-indigo-900/80 transition-colors text-xs font-semibold"
                      >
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
