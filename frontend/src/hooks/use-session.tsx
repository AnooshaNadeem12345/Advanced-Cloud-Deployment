'use client';

import {
  createContext,
  useContext,
  useState,
  useEffect,
  useCallback,
  type ReactNode,
} from 'react';
import { getSession, type UserSession } from '@/lib/auth-client';

/**
 * Session Context
 * 
 * Provides authentication state and session data throughout the application.
 * Handles session initialization and updates.
 */

interface SessionContextType {
  session: UserSession | null;
  isLoading: boolean;
  isAuthenticated: boolean;
  refreshSession: () => Promise<void>;
}

const SessionContext = createContext<SessionContextType | undefined>(undefined);

interface SessionProviderProps {
  children: ReactNode;
}

export function SessionProvider({ children }: SessionProviderProps) {
  const [session, setSession] = useState<UserSession | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  /**
   * Load session on mount
   */
  const loadSession = useCallback(async () => {
    try {
      setIsLoading(true);
      const { session: fetchedSession } = await getSession();
      setSession(fetchedSession);
    } catch (error) {
      console.error('Failed to load session:', error);
      setSession(null);
    } finally {
      setIsLoading(false);
    }
  }, []);

  /**
   * Refresh session
   */
  const refreshSession = useCallback(async () => {
    await loadSession();
  }, [loadSession]);

  // Load session on mount
  useEffect(() => {
    loadSession();
  }, [loadSession]);

  const value: SessionContextType = {
    session,
    isLoading,
    isAuthenticated: session !== null,
    refreshSession,
  };

  return (
    <SessionContext.Provider value={value}>
      {children}
    </SessionContext.Provider>
  );
}

/**
 * Use Session Hook
 * 
 * Access authentication state and session data.
 * Must be used within a SessionProvider.
 * 
 * @example
 * const { session, isAuthenticated, isLoading } = useSession();
 */
export function useSession(): SessionContextType {
  const context = useContext(SessionContext);
  if (context === undefined) {
    throw new Error('useSession must be used within a SessionProvider');
  }
  return context;
}

export default useSession;
