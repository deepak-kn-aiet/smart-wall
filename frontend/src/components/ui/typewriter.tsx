import { useState, useEffect } from 'react';

interface TypewriterProps {
  text: string;
  speed?: number;
  cursor?: boolean;
  loop?: boolean;
  deleteSpeed?: number;
  delay?: number;
  className?: string;
}

export function Typewriter({
  text,
  speed = 80,
  cursor = true,
  loop = false,
  deleteSpeed = 40,
  delay = 1500,
  className = '',
}: TypewriterProps) {
  const [displayText, setDisplayText] = useState('');
  const [isDeleting, setIsDeleting] = useState(false);
  const [currentIndex, setCurrentIndex] = useState(0);

  useEffect(() => {
    let timeout: ReturnType<typeof setTimeout>;

    if (!isDeleting && currentIndex < text.length) {

      timeout = setTimeout(() => {
        setDisplayText((prev) => prev + text[currentIndex]);
        setCurrentIndex((prev) => prev + 1);
      }, speed);
    } else if (!isDeleting && currentIndex === text.length) {
      if (loop) {
        timeout = setTimeout(() => {
          setIsDeleting(true);
        }, delay);
      }
    } else if (isDeleting && currentIndex > 0) {
      timeout = setTimeout(() => {
        setDisplayText((prev) => prev.slice(0, -1));
        setCurrentIndex((prev) => prev - 1);
      }, deleteSpeed);
    } else if (isDeleting && currentIndex === 0) {
      setIsDeleting(false);
    }

    return () => clearTimeout(timeout);
  }, [currentIndex, isDeleting, text, speed, deleteSpeed, delay, loop]);

  return (
    <span className={className}>
      {displayText}
      {cursor && (
        <span className="inline-block w-2 h-4 ml-1 bg-indigo-400 animate-pulse align-middle" />
      )}
    </span>
  );
}
