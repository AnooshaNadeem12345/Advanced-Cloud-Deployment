'use client';

import { type HTMLAttributes } from 'react';

/**
 * Character Count Component
 * 
 * Displays remaining characters for text inputs with validation.
 * Shows warning when approaching limit and error when exceeded.
 * 
 * @example
 * <CharacterCount current={50} max={100} />
 */

interface CharacterCountProps extends HTMLAttributes<HTMLDivElement> {
  current: number;
  max: number;
  showRemaining?: boolean;
}

export function CharacterCount({
  current,
  max,
  showRemaining = true,
  className = '',
  ...props
}: CharacterCountProps) {
  const remaining = max - current;
  const percentage = (current / max) * 100;

  // Determine color based on remaining characters
  const getColorClass = (): string => {
    if (remaining < 0) {
      return 'text-danger-600';
    }
    if (remaining <= 10) {
      return 'text-warning-600';
    }
    return 'text-gray-500';
  };

  return (
    <div
      className={`flex items-center justify-end text-xs ${getColorClass()} ${className}`}
      role="status"
      aria-live="polite"
      {...props}
    >
      {showRemaining ? (
        <span>
          {remaining > 0 ? remaining : 0} characters remaining
        </span>
      ) : (
        <span>
          {current} / {max}
        </span>
      )}

      {/* Progress indicator */}
      <div className="ml-2 h-1 w-16 rounded-full bg-gray-200">
        <div
          className={`h-full rounded-full transition-all duration-200 ${
            remaining < 0
              ? 'bg-danger-600'
              : remaining <= 10
                ? 'bg-warning-600'
                : 'bg-gray-400'
          }`}
          style={{ width: `${Math.min(percentage, 100)}%` }}
          aria-hidden="true"
        />
      </div>
    </div>
  );
}

export default CharacterCount;
