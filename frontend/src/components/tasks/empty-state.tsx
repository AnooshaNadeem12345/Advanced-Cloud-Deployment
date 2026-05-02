'use client';

import { type ReactNode } from 'react';

/**
 * Empty State Component
 * 
 * Displays when there are no tasks to show.
 * Includes an illustration, message, and optional call-to-action.
 * 
 * Features:
 * - Responsive illustration
 * - Customizable message and description
 * - Optional CTA button
 */

interface EmptyStateProps {
  title: string;
  description?: string;
  icon?: ReactNode;
  action?: ReactNode;
  className?: string;
}

const defaultTaskIcon = (
  <svg
    className="mx-auto h-16 w-16 text-white/10 sm:h-20 sm:w-20"
    fill="none"
    viewBox="0 0 24 24"
    stroke="currentColor"
    aria-hidden="true"
  >
    <path
      strokeLinecap="round"
      strokeLinejoin="round"
      strokeWidth={1}
      d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"
    />
  </svg>
);

export function EmptyState({
  title,
  description,
  icon = defaultTaskIcon,
  action,
  className = '',
}: EmptyStateProps) {
  return (
    <div className={`flex flex-col items-center justify-center py-16 px-4 text-center ${className}`}>
      {/* Icon with glassmorphism */}
      <div className="relative">
        <div className="w-24 h-24 sm:w-28 sm:h-28 rounded-2xl bg-white/5 backdrop-blur-md border border-white/10 flex items-center justify-center">
          {icon}
        </div>
        {/* Subtle glow effect */}
        <div
          className="absolute -inset-4 rounded-2xl bg-blue-500/5 blur-2xl pointer-events-none"
          aria-hidden="true"
        />
      </div>

      {/* Title */}
      <h3 className="mt-6 text-xl font-semibold text-white sm:text-2xl">
        {title}
      </h3>

      {/* Description */}
      {description && (
        <p className="mt-2 max-w-md text-sm sm:text-base text-slate-400 leading-relaxed">
          {description}
        </p>
      )}

      {/* Action/CTA */}
      {action && <div className="mt-8">{action}</div>}
    </div>
  );
}

export default EmptyState;
