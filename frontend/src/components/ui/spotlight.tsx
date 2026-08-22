import React, { useEffect } from 'react';
import { motion, useSpring } from 'framer-motion';
import { cn } from '../../lib/utils';

interface SpotlightProps {
  className?: string;
  fill?: string;
}

export const Spotlight: React.FC<SpotlightProps> = ({
  className,
  fill = 'rgba(99, 102, 241, 0.15)',
}) => {
  const mouseX = useSpring(0, { stiffness: 100, damping: 20 });
  const mouseY = useSpring(0, { stiffness: 100, damping: 20 });

  useEffect(() => {
    const handleMouseMove = (event: MouseEvent) => {
      mouseX.set(event.clientX);
      mouseY.set(event.clientY);
    };

    window.addEventListener('mousemove', handleMouseMove);
    return () => {
      window.removeEventListener('mousemove', handleMouseMove);
    };
  }, [mouseX, mouseY]);

  return (
    <motion.div
      className={cn(
        'pointer-events-none fixed inset-0 z-0 transition-opacity duration-300',
        className
      )}
      style={{
        background: `radial-gradient(600px circle at ${mouseX}px ${mouseY}px, ${fill}, transparent 80%)`,
      }}
    />
  );
};
