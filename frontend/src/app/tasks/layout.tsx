import type { Metadata } from 'next';
import { Header } from '@/components/layout/header';

/**
 * Tasks Layout
 *
 * Server Component layout for all task-related pages.
 * Includes the application header and main content area.
 * Dark theme with subtle grid pattern matching landing page.
 */

export const metadata: Metadata = {
  title: 'Tasks',
  description: 'Manage your tasks and boost productivity',
};

interface TasksLayoutProps {
  children: React.ReactNode;
}

export default function TasksLayout({ children }: TasksLayoutProps) {
  return (
    <div className="min-h-screen bg-[#030712] text-white overflow-hidden relative">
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
        className="fixed top-20 left-1/4 w-96 h-96 rounded-full bg-blue-600/5 blur-3xl pointer-events-none"
        aria-hidden="true"
      />
      <div
        className="fixed bottom-20 right-0 w-80 h-80 rounded-full bg-indigo-800/5 blur-3xl pointer-events-none"
        aria-hidden="true"
      />

      <Header />
      <main className="relative mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8 z-10">
        {children}
      </main>
    </div>
  );
}
