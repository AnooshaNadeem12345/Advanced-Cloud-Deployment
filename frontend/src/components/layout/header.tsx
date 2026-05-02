'use client';

import { useState } from 'react';
import Link from 'next/link';
import { SignOutButton } from '@/components/auth/signout-button';
import { getSessionSync } from '@/lib/auth-client';

/**
 * Header Component
 * 
 * Application header with logo, navigation, and user menu.
 * Responsive design with mobile menu support.
 * 
 * Features:
 * - Logo and app name
 * - User greeting
 * - Sign out button
 * - Mobile menu toggle
 * - Responsive layout
 */

interface HeaderProps {
  className?: string;
}

export function Header({ className = '' }: HeaderProps) {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const session = getSessionSync();
  const userName = session?.user?.name || session?.user?.email?.split('@')[0] || 'User';

  return (
    <header
      className={`sticky top-0 z-40 w-full border-b border-white/10 bg-black/60 backdrop-blur-lg ${className}`}
    >
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        {/* Logo */}
        <Link
          href="/tasks"
          className="flex items-center gap-2.5"
          aria-label="Task Manager Home"
        >
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-gradient-to-br from-blue-500 to-blue-600 shadow-lg shadow-blue-500/20">
            <svg
              className="h-5 w-5 text-white"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              aria-hidden="true"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2m-6 9l2 2 4-4"
              />
            </svg>
          </div>
          <span className="hidden text-lg font-semibold bg-gradient-to-r from-blue-400 to-blue-300 bg-clip-text text-transparent sm:inline-block">
            TaskFlow
          </span>
        </Link>

        {/* Desktop Navigation */}
        <div className="hidden items-center gap-4 sm:flex">
          {/* User Greeting */}
          <span className="text-sm text-slate-400">
            Welcome, <span className="font-medium text-white">{userName}</span>
          </span>

          {/* Sign Out */}
          <SignOutButton variant="secondary" size="sm" showLabel={true} />
        </div>

        {/* Mobile Menu Button */}
        <button
          type="button"
          onClick={() => setIsMobileMenuOpen(!isMobileMenuOpen)}
          className="flex h-10 w-10 items-center justify-center rounded-lg text-slate-400 hover:bg-white/5 hover:text-white focus:outline-none focus:ring-2 focus:ring-blue-500 sm:hidden"
          aria-label="Toggle menu"
          aria-expanded={isMobileMenuOpen}
        >
          {isMobileMenuOpen ? (
            <svg
              className="h-6 w-6"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              aria-hidden="true"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M6 18L18 6M6 6l12 12"
              />
            </svg>
          ) : (
            <svg
              className="h-6 w-6"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              aria-hidden="true"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M4 6h16M4 12h16M4 18h16"
              />
            </svg>
          )}
        </button>
      </div>

      {/* Mobile Menu */}
      {isMobileMenuOpen && (
        <div className="border-t border-white/10 bg-black/80 backdrop-blur-xl px-4 py-4 sm:hidden">
          <div className="space-y-4">
            {/* User Info */}
            <div className="pb-4 border-b border-white/10">
              <p className="text-sm text-slate-400">
                Welcome, <span className="font-medium text-white">{userName}</span>
              </p>
              <p className="text-xs text-slate-500 mt-1">
                {session?.user?.email}
              </p>
            </div>

            {/* Sign Out */}
            <SignOutButton
              variant="secondary"
              size="md"
              showLabel={true}
              className="w-full"
            />
          </div>
        </div>
      )}
    </header>
  );
}

export default Header;
