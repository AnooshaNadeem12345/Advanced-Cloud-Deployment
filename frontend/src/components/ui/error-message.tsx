'use client';

import { type HTMLAttributes } from 'react';

/**
 * Error Message Component
 * 
 * Displays error messages with consistent styling and accessibility.
 * Includes an error icon and proper ARIA attributes for screen readers.
 * 
 * @example
 * <ErrorMessage>Invalid email address</ErrorMessage>
 */

interface ErrorMessageProps extends HTMLAttributes<HTMLDivElement> {
  children: React.ReactNode;
  icon?: React.ReactNode;
  as?: 'p' | 'div' | 'span';
}

const defaultIcon = (
  <svg
    className="h-5 w-5 flex-shrink-0"
    fill="currentColor"
    viewBox="0 0 20 20"
    aria-hidden="true"
  >
    <path
      fillRule="evenodd"
      d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z"
      clipRule="evenodd"
    />
  </svg>
);

export function ErrorMessage({
  children,
  icon = defaultIcon,
  as = 'p',
  className = '',
  ...props
}: ErrorMessageProps) {
  const Component = as;

  return (
    <Component
      className={`error-message ${className}`}
      role="alert"
      {...props}
    >
      {icon}
      <span>{children}</span>
    </Component>
  );
}

export default ErrorMessage;
