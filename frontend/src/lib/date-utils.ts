/**
 * Date utility functions for task management.
 *
 * Provides formatting, parsing, and manipulation of dates.
 */

import { format, formatDistanceToNow, isPast, parseISO, addDays, addHours, addMinutes } from 'date-fns';

/**
 * Format a date for display.
 */
export function formatDate(date: Date | string | null | undefined): string {
  if (!date) return 'No due date';

  const dateObj = typeof date === 'string' ? parseISO(date) : date;
  return format(dateObj, 'MMM d, yyyy');
}

/**
 * Format a date with time for display.
 */
export function formatDateTime(date: Date | string | null | undefined): string {
  if (!date) return 'No due date';

  const dateObj = typeof date === 'string' ? parseISO(date) : date;
  return format(dateObj, 'MMM d, yyyy h:mm a');
}

/**
 * Format a date as relative time (e.g., "2 hours ago", "in 3 days").
 */
export function formatRelativeTime(date: Date | string | null | undefined): string {
  if (!date) return '';

  const dateObj = typeof date === 'string' ? parseISO(date) : date;
  return formatDistanceToNow(dateObj, { addSuffix: true });
}

/**
 * Check if a date is in the past (overdue).
 */
export function isOverdue(date: Date | string | null | undefined): boolean {
  if (!date) return false;

  const dateObj = typeof date === 'string' ? parseISO(date) : date;
  return isPast(dateObj);
}

/**
 * Get a date for a common relative time.
 */
export function getRelativeDate(offset: string): Date {
  const now = new Date();

  switch (offset) {
    case 'today':
      return now;
    case 'tomorrow':
      return addDays(now, 1);
    case '3-days':
      return addDays(now, 3);
    case '1-week':
      return addDays(now, 7);
    case '2-weeks':
      return addDays(now, 14);
    case '1-month':
      return addDays(now, 30);
    default:
      return now;
  }
}

/**
 * Parse a reminder offset string to a human-readable label.
 */
export function parseReminderOffset(offset: string): string {
  const match = offset.match(/^(-?)(\d+)\s+(day|days|hour|hours|minute|minutes|mins|min|week|weeks)s?$/i);

  if (!match) return offset;

  const [, sign, value, unit] = match;
  const num = parseInt(value, 10);
  const prefix = sign === '-' ? 'before' : 'after';

  let unitLabel = unit.toLowerCase();
  if (num === 1) {
    // Singular form
    unitLabel = unitLabel.replace(/s$/, '');
  }

  return `${num} ${unitLabel} ${prefix}`;
}

/**
 * Format a date for input[type="datetime-local"].
 */
export function formatForDateTimeInput(date: Date | string | null | undefined): string {
  if (!date) return '';

  const dateObj = typeof date === 'string' ? parseISO(date) : date;
  return format(dateObj, "yyyy-MM-dd'T'HH:mm");
}

/**
 * Parse a date from input[type="datetime-local"].
 */
export function parseFromDateTimeInput(value: string): Date | null {
  if (!value) return null;

  try {
    return parseISO(value);
  } catch {
    return null;
  }
}
