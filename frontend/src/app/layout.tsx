import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';
import { GlobalProviders } from '@/components/providers/global-providers';

const inter = Inter({
  subsets: ['latin'],
  display: 'swap',
  variable: '--font-inter',
});

export const metadata: Metadata = {
  title: {
    default: 'Task Manager',
    template: '%s | Task Manager',
  },
  description: 'A modern task management application to organize your work and boost productivity',
  keywords: ['tasks', 'productivity', 'management', 'todo', 'organization'],
  authors: [{ name: 'Task Manager Team' }],
  creator: 'Task Manager',
  publisher: 'Task Manager',
  robots: {
    index: false,
    follow: false,
  },
  icons: {
    icon: '/favicon.svg',
    apple: '/favicon.svg',
  },
};

interface RootLayoutProps {
  children: React.ReactNode;
}

export default function RootLayout({ children }: RootLayoutProps) {
  return (
    <html lang="en" className={inter.variable}>
      <body className={`${inter.className} min-h-screen bg-gray-50`}>
        <GlobalProviders>
          <main className="flex min-h-screen flex-col">{children}</main>
        </GlobalProviders>
      </body>
    </html>
  );
}
