import { Suspense, lazy, useState } from 'react';


const Spline = lazy(() => import('@splinetool/react-spline'));

interface SplineSceneProps {
  scene: string;
  className?: string;
}

export function SplineScene({ scene, className }: SplineSceneProps) {
  const [hasError, setHasError] = useState(false);

  if (hasError) {
    return (
      <div className="w-full h-full flex flex-col items-center justify-center p-6 text-center text-slate-400 bg-slate-900/40 rounded-2xl border border-slate-800">
        <p className="text-sm font-medium">Interactive 3D preview unavailable</p>
        <p className="text-xs text-slate-500 mt-1">Cost estimation tools remain fully operational</p>
      </div>
    );
  }

  return (
    <Suspense
      fallback={
        <div className="w-full h-full flex flex-col items-center justify-center p-6 text-center text-indigo-400/80 bg-slate-900/20 rounded-2xl">
          <div className="w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin mb-3"></div>
          <span className="text-xs font-medium text-slate-400 tracking-wide">Loading 3D Scene...</span>
        </div>
      }
    >
      <Spline
        scene={scene}
        className={className}
        onError={() => setHasError(true)}
      />
    </Suspense>
  );
}
