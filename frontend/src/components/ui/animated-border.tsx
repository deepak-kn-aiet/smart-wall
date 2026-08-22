import React from 'react';
import { cn } from '../../lib/utils';

interface AnimatedBorderProps {
  children: React.ReactNode;
  className?: string;
  duration?: number;
}

export const AnimatedBorder: React.FC<AnimatedBorderProps> = ({
  children,
  className,
  duration = 5,
}) => {
  return (
    <div className={cn('relative p-[2px] rounded-2xl overflow-hidden group', className)}>
      {/* Layer 1: Soft Blurred Neon Glow Trailing Light */}
      <div
        className="absolute inset-[-100%] pointer-events-none opacity-60 blur-md transition-opacity duration-300 group-hover:opacity-90"
        style={{
          background: `conic-gradient(from 0deg at 50% 50%, transparent 0deg, transparent 270deg, #00ff66 320deg, #39ff14 345deg, #7CFF00 360deg)`,
          animation: `spin ${duration}s linear infinite`,
        }}
      />

      {/* Layer 2: Sharp Moving Bright Perimeter Light */}
      <div
        className="absolute inset-[-100%] pointer-events-none"
        style={{
          background: `conic-gradient(from 0deg at 50% 50%, transparent 0deg, transparent 280deg, #00ff66 330deg, #39ff14 350deg, #7CFF00 360deg)`,
          animation: `spin ${duration}s linear infinite`,
        }}
      />

      {/* Layer 3: Inner Card Content Container */}
      <div className="relative z-10 rounded-[14px] bg-slate-900 h-full w-full">
        {children}
      </div>

      {/* Embedded CSS Animation Definition */}
      <style>{`
        @keyframes spin {
          from {
            transform: rotate(0deg);
          }
          to {
            transform: rotate(360deg);
          }
        }
      `}</style>
    </div>
  );
};
