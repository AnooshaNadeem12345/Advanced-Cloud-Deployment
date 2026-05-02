import type { Metadata } from 'next';
import Link from 'next/link';
import { Suspense } from 'react';
import { LoginForm } from '@/components/auth/login-form';

/**
 * Login Page
 *
 * Server Component that renders the login form with dark theme.
 * Redirects authenticated users to /tasks via middleware.
 */

export const metadata: Metadata = {
  title: 'Sign In',
  description: 'Sign in to your TaskFlow account',
};

export default function LoginPage() {
  return (
    <div className="relative flex min-h-screen items-center justify-center px-4 py-12 sm:px-6 lg:px-8 overflow-hidden bg-[#030712]">
      {/* Subtle grid pattern background */}
      <div
        className="absolute inset-0 pointer-events-none opacity-[0.03]"
        style={{
          backgroundImage: `
            linear-gradient(rgba(255, 255, 255, 0.1) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255, 255, 255, 0.1) 1px, transparent 1px)
          `,
          backgroundSize: '60px 60px',
        }}
        aria-hidden="true"
      />

      {/* Gradient orbs for ambient lighting */}
      <div
        className="absolute top-20 left-1/4 w-96 h-96 rounded-full bg-blue-600/10 blur-3xl pointer-events-none"
        aria-hidden="true"
      />
      <div
        className="absolute bottom-20 right-0 w-80 h-80 rounded-full bg-indigo-800/10 blur-3xl pointer-events-none"
        aria-hidden="true"
      />

      {/* Content */}
      <div className="relative z-10 w-full max-w-md space-y-8">
        {/* Logo */}
        <div className="flex justify-center">
          <Link href="/" className="group flex items-center gap-3">
            <div className="flex h-14 w-14 items-center justify-center rounded-xl bg-gradient-to-br from-blue-500 to-blue-600 shadow-lg shadow-blue-500/20 group-hover:shadow-blue-500/40 transition-shadow duration-300">
              <svg
                className="h-7 w-7 text-white"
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
            <span className="hidden text-2xl font-bold bg-gradient-to-r from-blue-400 to-blue-300 bg-clip-text text-transparent sm:inline-block">
              TaskFlow
            </span>
          </Link>
        </div>

        {/* Login Form - Glassmorphism Card */}
        <div className="relative rounded-2xl bg-white/5 backdrop-blur-xl border border-white/10 p-8 shadow-2xl">
          {/* Subtle glow effect */}
          <div
            className="absolute -inset-px rounded-2xl bg-blue-500/5 blur-xl pointer-events-none"
            aria-hidden="true"
          />
          <Suspense fallback={<div className="text-center text-slate-400 py-4">Loading form...</div>}>
            <LoginForm />
          </Suspense>
        </div>

        {/* Back to home link */}
        <div className="text-center">
          <Link
            href="/"
            className="text-sm text-slate-400 hover:text-white transition-colors duration-200"
          >
            ← Back to home
          </Link>
        </div>
      </div>
    </div>
  );
}
