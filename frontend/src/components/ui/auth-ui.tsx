import React from 'react';
import { Link } from 'react-router-dom';
import { Paintbrush } from 'lucide-react';
import { Typewriter } from './typewriter';
import { Spotlight } from './spotlight';

interface AuthUIProps {
  children: React.ReactNode;
}

export const AuthUI: React.FC<AuthUIProps> = ({ children }) => {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex relative overflow-hidden select-none">
      {/* Background Glow */}
      <Spotlight fill="rgba(99, 102, 241, 0.12)" />

      {/* Left Column: Real Auth Form */}
      <div className="flex-1 flex flex-col justify-between p-6 sm:p-12 lg:px-16 z-10 min-h-screen">
        {/* Brand Header */}
        <header className="flex items-center justify-between">
          <Link to="/" className="flex items-center space-x-3 group">
            <div className="w-9 h-9 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400 group-hover:scale-105 transition-transform">
              <Paintbrush className="w-5 h-5" />
            </div>
            <div>
              <span className="text-sm font-bold text-white tracking-tight block leading-none">Smart Paint</span>
              <span className="text-[11px] text-slate-400 leading-none">Cost Estimator</span>
            </div>
          </Link>
        </header>

        {/* Center Form Slot */}
        <main className="my-auto py-8 w-full max-w-md mx-auto">
          {children}
        </main>

        {/* Footer */}
        <footer className="text-xs text-slate-500 text-center sm:text-left">
          Smart Building Painting Cost Estimator &copy; {new Date().getFullYear()}
        </footer>
      </div>

      {/* Right Column: Visual Panel (Desktop only) */}
      <div className="hidden lg:flex lg:w-1/2 relative bg-slate-900 overflow-hidden border-l border-slate-800/80">
        {/* Background Image with Dark Gradient Overlay */}
        <div
          className="absolute inset-0 bg-cover bg-center transition-transform duration-700 hover:scale-105"
          style={{
            backgroundImage: `url('https://images.unsplash.com/photo-1562259949-e8e7689d7828?auto=format&fit=crop&q=80&w=1600')`,
          }}
        />
        <div className="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/60 to-slate-950/20" />

        {/* Floating Accent Card / Quote */}
        <div className="relative z-10 m-auto p-12 max-w-lg text-left space-y-4">
          <div className="p-6 rounded-2xl bg-slate-900/70 border border-slate-800/80 backdrop-blur-md shadow-2xl space-y-3">
            <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-indigo-600/20 border border-indigo-500/30 text-indigo-300 text-xs font-medium">
              <span>SaaS Painting Solutions</span>
            </div>

            <p className="text-xl font-semibold text-slate-100 leading-relaxed min-h-[3rem]">
              "<Typewriter text="Welcome Back! The journey continues." speed={70} delay={3000} loop={true} />"
            </p>

            <p className="text-xs font-medium text-slate-400 pt-2 border-t border-slate-800">
              — Smart Building Painting Cost Estimator
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
