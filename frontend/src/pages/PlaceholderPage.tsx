import React from 'react';
import type { LucideIcon } from 'lucide-react';


interface PlaceholderPageProps {
  title: string;
  description?: string;
  icon?: LucideIcon;
}

export const PlaceholderPage: React.FC<PlaceholderPageProps> = ({
  title,
  description = 'Coming soon.',
  icon: Icon,
}) => {
  return (
    <div className="flex flex-col items-center justify-center min-h-[60vh] text-center p-6">
      <div className="bg-slate-900/80 border border-slate-800 p-8 rounded-2xl max-w-md w-full shadow-lg">
        {Icon && (
          <div className="w-12 h-12 rounded-xl bg-indigo-600/15 border border-indigo-500/20 text-indigo-400 mx-auto flex items-center justify-center mb-4">
            <Icon className="w-6 h-6" />
          </div>
        )}
        <h2 className="text-2xl font-bold text-slate-100 mb-2">{title}</h2>
        <p className="text-slate-400 text-sm">{description}</p>
      </div>
    </div>
  );
};
