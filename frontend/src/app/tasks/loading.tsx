// Spinner import is kept for future enhancements even if not currently used
// eslint-disable-next-line @typescript-eslint/no-unused-vars
import { Spinner } from '@/components/ui/spinner';

/**
 * Tasks Loading State
 * 
 * Skeleton loading UI for the tasks page.
 * Displays while tasks are being fetched.
 */

export default function TasksLoading() {
  return (
    <div className="space-y-6">
      {/* Header Skeleton */}
      <div className="flex items-center justify-between">
        <div>
          <div className="h-8 w-32 animate-pulse rounded bg-gray-200" />
          <div className="mt-2 h-4 w-48 animate-pulse rounded bg-gray-200" />
        </div>
        <div className="h-10 w-28 animate-pulse rounded-lg bg-gray-200" />
      </div>

      {/* Filter Tabs Skeleton */}
      <div className="flex gap-4 border-b border-gray-200 pb-3">
        <div className="h-6 w-16 animate-pulse rounded bg-gray-200" />
        <div className="h-6 w-20 animate-pulse rounded bg-gray-200" />
        <div className="h-6 w-24 animate-pulse rounded bg-gray-200" />
      </div>

      {/* Task List Skeleton */}
      <div className="space-y-3">
        {[1, 2, 3, 4, 5].map((i) => (
          <div
            key={i}
            className="flex items-start gap-3 rounded-lg border border-gray-200 bg-white p-4"
          >
            {/* Checkbox Skeleton */}
            <div className="h-6 w-6 animate-pulse rounded border-2 border-gray-200" />

            {/* Content Skeleton */}
            <div className="flex-1 space-y-2">
              <div className="h-5 w-3/4 animate-pulse rounded bg-gray-200" />
              <div className="h-4 w-full animate-pulse rounded bg-gray-200" />
              <div className="flex gap-2">
                <div className="h-5 w-16 animate-pulse rounded-full bg-gray-200" />
                <div className="h-5 w-24 animate-pulse rounded-full bg-gray-200" />
              </div>
            </div>

            {/* Actions Skeleton */}
            <div className="h-9 w-9 animate-pulse rounded-lg bg-gray-200" />
          </div>
        ))}
      </div>
    </div>
  );
}
