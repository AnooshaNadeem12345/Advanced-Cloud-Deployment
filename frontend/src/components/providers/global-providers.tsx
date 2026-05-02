'use client';

/**
 * Global Providers
 *
 * Wraps the application with necessary context providers.
 * This component manages global state and providers that need to be available
 * throughout the entire application.
 */

import React, { useState, type ReactNode } from 'react';
import { SessionProvider } from '@/hooks/use-session';

interface GlobalProvidersProps {
  children: ReactNode;
}

/**
 * Error Boundary Component for catching render errors
 */
class ErrorBoundary extends React.Component<
  { children: ReactNode },
  { hasError: boolean }
> {
  constructor(props: { children: ReactNode }) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError(): { hasError: boolean } {
    return { hasError: true };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo): void {
    console.error('ErrorBoundary caught an error:', error, errorInfo);
  }

  render(): ReactNode {
    if (this.state.hasError) {
      return (
        <div className="flex min-h-screen items-center justify-center p-4">
          <div className="text-center">
            <h1 className="text-2xl font-bold text-gray-900">
              Something went wrong
            </h1>
            <p className="mt-2 text-gray-600">
              Please refresh the page and try again.
            </p>
            <button
              onClick={() => window.location.reload()}
              className="mt-4 btn-primary"
              type="button"
            >
              Refresh Page
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

/**
 * Loading State Provider
 * 
 * Manages global loading state for the application.
 */
interface LoadingContextType {
  isLoading: boolean;
  setIsLoading: (loading: boolean) => void;
}

const LoadingContext = React.createContext<LoadingContextType | undefined>(
  undefined
);

function LoadingProvider({ children }: { children: ReactNode }) {
  const [isLoading, setIsLoading] = useState(false);

  return (
    <LoadingContext.Provider value={{ isLoading, setIsLoading }}>
      {children}
    </LoadingContext.Provider>
  );
}

function useLoading(): LoadingContextType {
  const context = React.useContext(LoadingContext);
  if (context === undefined) {
    throw new Error('useLoading must be used within a LoadingProvider');
  }
  return context;
}

/**
 * Toast Notification Provider
 * 
 * Manages toast notifications for user feedback.
 */
interface Toast {
  id: string;
  message: string;
  type: 'success' | 'error' | 'info' | 'warning';
  duration?: number;
}

interface ToastContextType {
  toasts: Toast[];
  addToast: (
    message: string,
    type: Toast['type'],
    duration?: number
  ) => void;
  removeToast: (id: string) => void;
}

const ToastContext = React.createContext<ToastContextType | undefined>(
  undefined
);

function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<Toast[]>([]);

  const addToast = React.useCallback(
    (message: string, type: Toast['type'], duration: number = 5000) => {
      const id = `toast_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
      const toast: Toast = { id, message, type, duration };

      setToasts((prev) => [...prev, toast]);

      // Auto-remove after duration
      if (duration > 0) {
        setTimeout(() => {
          setToasts((prev) => prev.filter((t) => t.id !== id));
        }, duration);
      }
    },
    []
  );

  const removeToast = React.useCallback((id: string) => {
    setToasts((prev) => prev.filter((t) => t.id !== id));
  }, []);

  return (
    <ToastContext.Provider value={{ toasts, addToast, removeToast }}>
      {children}
      {/* Toast Container */}
      <div
        aria-live="polite"
        aria-atomic="true"
        className="fixed bottom-4 right-4 z-50 flex flex-col gap-2 sm:bottom-6 sm:right-6"
      >
        {toasts.map((toast) => (
          <div
            key={toast.id}
            role="status"
            className={`
              flex items-center gap-3 rounded-lg px-4 py-3 shadow-lg
              transform transition-all duration-300 slide-in-right
              ${
                toast.type === 'success'
                  ? 'bg-success-50 text-success-800 border border-success-200'
                  : toast.type === 'error'
                    ? 'bg-danger-50 text-danger-800 border border-danger-200'
                    : toast.type === 'warning'
                      ? 'bg-yellow-50 text-yellow-800 border border-yellow-200'
                      : 'bg-primary-50 text-primary-800 border border-primary-200'
              }
            `}
          >
            <span className="text-sm font-medium">{toast.message}</span>
            <button
              onClick={() => removeToast(toast.id)}
              className="ml-auto text-current opacity-60 hover:opacity-100"
              aria-label="Dismiss notification"
              type="button"
            >
              <svg
                className="h-4 w-4"
                fill="none"
                viewBox="0 0 24 24"
                stroke="currentColor"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M6 18L18 6M6 6l12 12"
                />
              </svg>
            </button>
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}

function useToast(): ToastContextType {
  const context = React.useContext(ToastContext);
  if (context === undefined) {
    throw new Error('useToast must be used within a ToastProvider');
  }
  return context;
}

/**
 * Main GlobalProviders component
 * 
 * Combines all global providers into a single component.
 */
export function GlobalProviders({ children }: GlobalProvidersProps) {
  return (
    <ErrorBoundary>
      <SessionProvider>
        <ToastProvider>
          <LoadingProvider>{children}</LoadingProvider>
        </ToastProvider>
      </SessionProvider>
    </ErrorBoundary>
  );
}

// Export hooks for use in components
export { useLoading, useToast };
