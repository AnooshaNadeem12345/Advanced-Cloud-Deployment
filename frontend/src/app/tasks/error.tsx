'use client';

import { useEffect } from 'react';
import { Button } from '@/components/ui/button';
import { ErrorMessage } from '@/components/ui/error-message';

/**
 * Tasks Error State
 * 
 * Error boundary UI for the tasks page.
 * Displays when an error occurs during task operations.
 */

interface TasksErrorProps {
  error: Error & { digest?: string };
  reset: () => void;
}

export default function TasksError({ error, reset }: TasksErrorProps) {
  useEffect(() => {
    // Log error to error reporting service
    console.error('Tasks page error:', error);
  }, [error]);

  return (
    <div className="flex min-h-[400px] flex-col items-center justify-center py-12">
      {/* Error Icon */}
      <div className="mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-danger-100">
        <svg
          className="h-8 w-8 text-danger-600"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
          aria-hidden="true"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
          />
        </svg>
      </div>

      {/* Error Message */}
      <h2 className="mb-2 text-xl font-semibold text-gray-900">
        Something went wrong
      </h2>
      <ErrorMessage as="p" className="mb-6 text-center">
        {error.message || 'Failed to load tasks. Please try again.'}
      </ErrorMessage>

      {/* Actions */}
      <div className="flex gap-3">
        <Button
          variant="secondary"
          onClick={() => (window.location.href = '/tasks')}
        >
          Try Again
        </Button>
        <Button variant="primary" onClick={reset}>
          Reload
        </Button>
      </div>
    </div>
  );
}
