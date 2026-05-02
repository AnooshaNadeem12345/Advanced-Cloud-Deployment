import Link from 'next/link';
import { Button } from '@/components/ui/button';

/**
 * Not Found Page (404)
 * 
 * Custom 404 page for unmatched routes.
 */

export default function NotFound() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center px-4 py-12 sm:px-6 lg:px-8">
      {/* 404 Illustration */}
      <div className="text-center">
        <h1 className="text-9xl font-bold text-primary-600">404</h1>
        
        <h2 className="mt-4 text-2xl font-semibold text-gray-900 sm:text-3xl">
          Page not found
        </h2>
        
        <p className="mt-3 max-w-md text-gray-600 sm:text-base">
          Sorry, we couldn&apos;t find the page you&apos;re looking for. 
          It might have been moved or doesn&apos;t exist.
        </p>

        {/* Actions */}
        <div className="mt-8 flex flex-col gap-3 sm:flex-row sm:justify-center">
          <Link href="/tasks">
            <Button variant="primary" size="lg">
              Go to Tasks
            </Button>
          </Link>
          <Link href="/">
            <Button variant="secondary" size="lg">
              Go Home
            </Button>
          </Link>
        </div>
      </div>

      {/* Decorative Elements */}
      <div className="mt-16 hidden sm:block">
        <svg
          className="h-32 w-32 text-gray-200"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
          aria-hidden="true"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={0.5}
            d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
          />
        </svg>
      </div>
    </div>
  );
}
