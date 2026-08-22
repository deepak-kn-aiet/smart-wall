import React from 'react';
import type { LucideIcon } from 'lucide-react';


interface DashboardCardProps {
  title: string;
  value?: string;
  subtitle: string;
  icon: LucideIcon;
}

export const DashboardCard: React.FC<DashboardCardProps> = ({
  title,
  value = '—',
  subtitle,
  icon: Icon,
}) => {
  return (
    <div className="bg-slate-800/60 border border-slate-700/60 rounded-xl p-5 shadow-sm hover:border-slate-600/80 transition-colors">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs font-medium text-slate-400 uppercase tracking-wider">{title}</p>
          <p className="text-2xl font-bold text-slate-100 mt-1">{value}</p>
        </div>
        <div className="w-10 h-10 rounded-lg bg-indigo-600/15 border border-indigo-500/20 flex items-center justify-center text-indigo-400">
          <Icon className="w-5 h-5" />
        </div>
      </div>
      <p className="text-xs text-slate-500 mt-3">{subtitle}</p>
    </div>
  );
};
