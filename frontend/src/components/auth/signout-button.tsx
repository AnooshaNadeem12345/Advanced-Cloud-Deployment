'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { signOut } from '@/lib/auth-client';
import { Button } from '@/components/ui/button';
import { useToast } from '@/components/providers/global-providers';

/**
 * Sign Out Button Component
 * 
 * Handles user logout with confirmation and loading state.
 * Clears session and redirects to login page.
 * 
 * Features:
 * - Loading state during logout
 * - Error handling
 * - Redirect to login on success
 */

interface SignOutButtonProps {
  variant?: 'primary' | 'secondary' | 'danger' | 'ghost';
  size?: 'sm' | 'md' | 'lg';
  showLabel?: boolean;
  className?: string;
}

export function SignOutButton({
  variant = 'ghost',
  size = 'md',
  showLabel = true,
  className = '',
}: SignOutButtonProps) {
  const router = useRouter();
  const { addToast } = useToast();
  
  const [isLoading, setIsLoading] = useState(false);

  /**
   * Handle sign out
   */
  const handleSignOut = async () => {
    setIsLoading(true);

    try {
      const result = await signOut();

      if (result.success) {
        addToast('Signed out successfully', 'success');
        router.push('/login');
        router.refresh();
      } else {
        addToast(result.error || 'Failed to sign out', 'error');
      }
    } catch {
      addToast('An error occurred while signing out', 'error');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Button
      variant={variant}
      size={size}
      onClick={handleSignOut}
      loading={isLoading}
      disabled={isLoading}
      className={className}
      aria-label="Sign out"
    >
      {showLabel && 'Sign out'}
      {!showLabel && (
        <svg
          className="h-5 w-5"
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
          aria-hidden="true"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1"
          />
        </svg>
      )}
    </Button>
  );
}

export default SignOutButton;
