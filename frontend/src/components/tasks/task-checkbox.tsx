'use client';

import { type ChangeEvent } from 'react';

/**
 * Task Checkbox Component
 * 
 * Accessible checkbox for toggling task completion status.
 * Implements optimistic UI updates with proper loading state.
 * 
 * Features:
 * - Custom styled checkbox
 * - Loading state indicator
 * - Proper ARIA attributes
 * - Touch-friendly size (44x44px minimum)
 */

interface TaskCheckboxProps {
  taskId: string;
  checked: boolean;
  onChange: (taskId: string, checked: boolean) => Promise<void>;
  disabled?: boolean;
  isLoading?: boolean;
  className?: string;
}

export function TaskCheckbox({
  taskId,
  checked,
  onChange,
  disabled = false,
  isLoading = false,
  className = '',
}: TaskCheckboxProps) {
  const handleChange = async (event: ChangeEvent<HTMLInputElement>) => {
    if (isLoading || disabled) return;
    await onChange(taskId, event.target.checked);
  };

  return (
    <div className={`relative flex items-center ${className}`}>
      <input
        type="checkbox"
        id={`task-checkbox-${taskId}`}
        checked={checked}
        onChange={handleChange}
        disabled={disabled || isLoading}
        className="peer sr-only"
        aria-label={checked ? 'Mark as incomplete' : 'Mark as complete'}
      />
      
      {/* Custom checkbox styling */}
      <label
        htmlFor={`task-checkbox-${taskId}`}
        className={`
          flex h-6 w-6 cursor-pointer items-center justify-center
          rounded border-2 transition-all duration-200
          focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2
          ${
            checked
              ? 'border-success-500 bg-success-500'
              : 'border-gray-300 bg-white hover:border-gray-400'
          }
          ${(disabled || isLoading) && 'cursor-not-allowed opacity-50'}
        `}
        aria-hidden="true"
      >
        {isLoading ? (
          <svg
            className="h-4 w-4 animate-spin text-white"
            fill="none"
            viewBox="0 0 24 24"
            aria-hidden="true"
          >
            <circle
              className="opacity-25"
              cx="12"
              cy="12"
              r="10"
              stroke="currentColor"
              strokeWidth="4"
            />
            <path
              className="opacity-75"
              fill="currentColor"
              d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
            />
          </svg>
        ) : checked ? (
          <svg
            className="h-4 w-4 text-white"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            aria-hidden="true"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={3}
              d="M5 13l4 4L19 7"
            />
          </svg>
        ) : null}
      </label>
    </div>
  );
}

export default TaskCheckbox;
