import React from 'react';

interface PlaceholderCardProps {
  title: string;
  description: string;
}

export const PlaceholderCard: React.FC<PlaceholderCardProps> = ({ title, description }) => {
  return (
    <div className="p-4 rounded-lg bg-slate-800 border border-slate-700 text-left">
      <h3 className="text-lg font-semibold text-indigo-400 mb-1">{title}</h3>
      <p className="text-slate-400 text-sm">{description}</p>
    </div>
  );
};
