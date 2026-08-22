import React from 'react';
import { Link } from 'react-router-dom';
import { Paintbrush, ArrowRight, ShieldCheck, Zap, BarChart3 } from 'lucide-react';
import { SplineScene } from '../components/ui/spline';
import { Spotlight } from '../components/ui/spotlight';

export const HomePage: React.FC = () => {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col justify-between relative overflow-hidden select-none">
      {/* Background Glow & Spotlight */}
      <Spotlight fill="rgba(99, 102, 241, 0.12)" />
      
      {/* Ambient background blur circles */}
      <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[500px] h-[500px] bg-indigo-600/10 rounded-full blur-3xl pointer-events-none" />

      {/* Top Header Navbar */}
      <header className="relative z-10 max-w-7xl mx-auto w-full px-6 py-5 flex items-center justify-between border-b border-slate-800/80 backdrop-blur-sm">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-indigo-600/20 border border-indigo-500/30 flex items-center justify-center text-indigo-400 shadow-inner">
            <Paintbrush className="w-5 h-5" />
          </div>
          <div>
            <span className="text-base font-bold text-white tracking-tight block leading-none">Smart Paint</span>
            <span className="text-xs text-slate-400 leading-none">Cost Estimator</span>
          </div>
        </div>

        <nav className="flex items-center space-x-3">
          <Link
            to="/login"
            className="px-4 py-2 text-sm font-medium text-slate-300 hover:text-white transition-colors"
          >
            Sign In
          </Link>
          <Link
            to="/dashboard"
            className="px-4 py-2 text-sm font-medium rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white shadow-lg shadow-indigo-600/20 transition-all border border-indigo-500/40"
          >
            Dashboard
          </Link>
        </nav>
      </header>

      {/* Hero Section */}
      <main className="relative z-10 flex-1 max-w-7xl mx-auto w-full px-6 py-12 lg:py-16 flex flex-col lg:flex-row items-center justify-between gap-12">
        {/* Left Column: Hero Content */}
        <div className="w-full lg:w-1/2 text-left space-y-6">
          <div className="inline-flex items-center space-x-2 px-3.5 py-1.5 rounded-full bg-indigo-950/60 border border-indigo-500/30 text-indigo-300 text-xs font-semibold tracking-wide">
            <Zap className="w-3.5 h-3.5 text-indigo-400" />
            <span>Smart Estimations & Quotation Generator</span>
          </div>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold text-white tracking-tight leading-[1.15]">
            Smart Building <br />
            <span className="bg-gradient-to-r from-indigo-400 via-purple-300 to-indigo-200 bg-clip-text text-transparent">
              Painting Cost
            </span> Estimator
          </h1>

          <p className="text-base sm:text-lg text-slate-400 max-w-xl font-normal leading-relaxed">
            Calculate paint, material, and labour costs accurately for every room and building. Create professional estimates and quotations in minutes.
          </p>

          <div className="flex flex-col sm:flex-row items-stretch sm:items-center gap-4 pt-2">
            <Link
              to="/login"
              className="inline-flex items-center justify-center px-6 py-3.5 rounded-xl bg-indigo-600 hover:bg-indigo-500 text-white font-semibold text-sm shadow-xl shadow-indigo-600/25 transition-all border border-indigo-400/30 group"
            >
              <span>Get Started</span>
              <ArrowRight className="w-4 h-4 ml-2 group-hover:translate-x-1 transition-transform" />
            </Link>

            <Link
              to="/dashboard"
              className="inline-flex items-center justify-center px-6 py-3.5 rounded-xl bg-slate-900 hover:bg-slate-800 text-slate-200 font-semibold text-sm transition-all border border-slate-700/80"
            >
              Go to Dashboard
            </Link>
          </div>

          {/* Feature Badges */}
          <div className="pt-6 border-t border-slate-800/80 grid grid-cols-3 gap-4 text-slate-400 text-xs font-medium">
            <div className="flex items-center space-x-2">
              <ShieldCheck className="w-4 h-4 text-indigo-400 shrink-0" />
              <span>Precise Material Calc</span>
            </div>
            <div className="flex items-center space-x-2">
              <BarChart3 className="w-4 h-4 text-purple-400 shrink-0" />
              <span>Instant PDF Quotations</span>
            </div>
            <div className="flex items-center space-x-2">
              <Zap className="w-4 h-4 text-indigo-400 shrink-0" />
              <span>Labour Rate Controls</span>
            </div>
          </div>
        </div>

        {/* Right Column: Interactive Spline 3D Scene */}
        <div className="w-full lg:w-1/2 h-[400px] sm:h-[480px] lg:h-[550px] relative rounded-3xl overflow-hidden bg-slate-900/40 border border-slate-800/80 shadow-2xl backdrop-blur-sm">
          <SplineScene
            scene="https://prod.spline.design/kZDDjO5HuC9GJUM2/scene.splinecode"
            className="w-full h-full"
          />
        </div>
      </main>

      {/* Footer */}
      <footer className="relative z-10 border-t border-slate-800/80 max-w-7xl mx-auto w-full px-6 py-6 text-center text-xs text-slate-500">
        Smart Building Painting Cost Estimator &copy; {new Date().getFullYear()} — Professional SaaS Estimations
      </footer>
    </div>
  );
};
