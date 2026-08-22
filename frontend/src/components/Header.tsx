import React from 'react';
import { Menu, User as UserIcon } from 'lucide-react';
import { useAuth } from '../context/AuthContext';

interface HeaderProps {
  onMenuToggle: () => void;
  title?: string;
}

export const Header: React.FC<HeaderProps> = ({ onMenuToggle, title = 'Dashboard' }) => {
  const { user } = useAuth();

  return (
    <header className="h-16 bg-slate-900/80 border-b border-slate-800 px-4 sm:px-8 flex items-center justify-between sticky top-0 z-10 backdrop-blur-md">
      <div className="flex items-center space-x-3">
        <button
          onClick={onMenuToggle}
          aria-label="Open navigation"
          className="lg:hidden p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors cursor-pointer"
        >
          <Menu className="w-5 h-5" />
        </button>
        <h1 className="text-lg font-semibold text-white tracking-tight">{title}</h1>
      </div>

      <div className="flex items-center space-x-3">
        <div className="flex items-center space-x-3 bg-slate-800/60 border border-slate-700/50 px-3 py-1.5 rounded-full">
          <div className="w-7 h-7 rounded-full bg-indigo-600/30 text-indigo-400 border border-indigo-500/40 flex items-center justify-center font-bold text-xs">
            {user?.name ? user.name.charAt(0).toUpperCase() : <UserIcon className="w-3.5 h-3.5" />}
          </div>
          <div className="hidden sm:block text-left">
            <p className="text-xs font-semibold text-slate-200 leading-tight">
              {user?.name ? `Welcome, ${user.name}` : 'Welcome'}
            </p>
            {user?.email && (
              <p className="text-[10px] text-slate-400 leading-tight">{user.email}</p>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};
