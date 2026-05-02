/**
 * Better Auth Client (Spec 2)
 *
 * This client handles all authentication operations with the Better Auth server.
 * It provides a clean interface for login, signup, session management, and logout.
 *
 * NOTE: This is a placeholder implementation. The actual Better Auth client
 * will be generated/provided by Spec 2 (Authentication) implementation.
 */

import { v4 as uuidv4 } from 'uuid';
import type { UserSession, LoginCredentials, SignupCredentials } from '@/types/task';

/**
 * Auth client configuration
 * Note: baseURL is used for fallback if NEXT_PUBLIC_BETTER_AUTH_URL is not set
 */
// eslint-disable-next-line @typescript-eslint/no-unused-vars
const AUTH_CONFIG = {
  baseURL: process.env.NEXT_PUBLIC_BETTER_AUTH_URL || 'http://localhost:3000',
};

/**
 * Check if we're in a browser environment
 */
const isBrowser = typeof window !== 'undefined';

/**
 * Get stored session from localStorage
 */
function getStoredSession(): UserSession | null {
  if (!isBrowser) return null;

  try {
    const stored = localStorage.getItem('auth_session');
    if (!stored) return null;

    const parsed = JSON.parse(stored);

    // MIGRATION: Clear old sessions with invalid user IDs (user_123... format)
    // Valid UUIDs should match: xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
    const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
    if (parsed.user?.id && !uuidRegex.test(parsed.user.id)) {
      console.warn('Clearing invalid session with non-UUID user ID:', parsed.user.id);
      clearStoredSession();
      return null;
    }

    // Convert date strings back to Date objects
    if (parsed.expiresAt) {
      parsed.expiresAt = new Date(parsed.expiresAt);
    }
    if (parsed.user?.createdAt) {
      parsed.user.createdAt = new Date(parsed.user.createdAt);
    }
    if (parsed.user?.updatedAt) {
      parsed.user.updatedAt = new Date(parsed.user.updatedAt);
    }

    return parsed as UserSession;
  } catch {
    return null;
  }
}

/**
 * Store session in localStorage and set a cookie for middleware
 */
function storeSession(session: UserSession): void {
  if (!isBrowser) return;
  localStorage.setItem('auth_session', JSON.stringify(session));
  // Also set a cookie so middleware can detect authentication
  // Cookie must be set on the same domain for middleware to read it
  const expires = session.expiresAt.toUTCString();
  document.cookie = `auth_session=${encodeURIComponent(JSON.stringify(session))}; expires=${expires}; path=/; SameSite=Lax`;
}

/**
 * Clear stored session and remove cookie
 */
function clearStoredSession(): void {
  if (!isBrowser) return;
  localStorage.removeItem('auth_session');
  // Also remove the cookie
  document.cookie = 'auth_session=; expires=Thu, 01 Jan 1970 00:00:00 UTC; path=/;';
}

/**
 * Check if session is expired
 */
function isSessionExpired(session: UserSession): boolean {
  return new Date() >= session.expiresAt;
}

/**
 * Sign up a new user
 */
export async function signUp(credentials: SignupCredentials): Promise<{
  success: boolean;
  session?: UserSession;
  error?: string;
}> {
  try {
    // Placeholder: Replace with actual Better Auth client call
    // const { data, error } = await authClient.signUp.email(credentials);
    
    // Simulated API call for development
    await new Promise((resolve) => setTimeout(resolve, 500));

    // This would be replaced by actual Better Auth response
    const mockSession: UserSession = {
      user: {
        id: uuidv4(),
        email: credentials.email,
        name: credentials.name,
        emailVerified: false,
        image: null,
        createdAt: new Date(),
        updatedAt: new Date(),
      },
      expiresAt: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000), // 7 days
    };
    
    storeSession(mockSession);
    
    return {
      success: true,
      session: mockSession,
    };
  } catch (error) {
    console.error('Sign up error:', error);
    return {
      success: false,
      error: error instanceof Error ? error.message : 'Failed to sign up',
    };
  }
}

/**
 * Sign in an existing user
 */
export async function signIn(credentials: LoginCredentials): Promise<{
  success: boolean;
  session?: UserSession;
  error?: string;
}> {
  try {
    // Placeholder: Replace with actual Better Auth client call
    // const { data, error } = await authClient.signIn.email(credentials);
    
    // Simulated API call for development
    await new Promise((resolve) => setTimeout(resolve, 500));

    // This would be replaced by actual Better Auth response
    const mockSession: UserSession = {
      user: {
        id: uuidv4(),
        email: credentials.email,
        name: credentials.email.split('@')[0],
        emailVerified: true,
        image: null,
        createdAt: new Date(),
        updatedAt: new Date(),
      },
      expiresAt: new Date(Date.now() + 7 * 24 * 60 * 60 * 1000), // 7 days
    };
    
    storeSession(mockSession);
    
    return {
      success: true,
      session: mockSession,
    };
  } catch (error) {
    console.error('Sign in error:', error);
    return {
      success: false,
      error: error instanceof Error ? error.message : 'Failed to sign in',
    };
  }
}

/**
 * Sign out the current user
 */
export async function signOut(): Promise<{
  success: boolean;
  error?: string;
}> {
  try {
    // Placeholder: Replace with actual Better Auth client call
    // await authClient.signOut();
    
    clearStoredSession();
    
    return {
      success: true,
    };
  } catch (error) {
    console.error('Sign out error:', error);
    return {
      success: false,
      error: error instanceof Error ? error.message : 'Failed to sign out',
    };
  }
}

/**
 * Get the current session
 */
export async function getSession(): Promise<{
  session: UserSession | null;
  error?: string;
}> {
  try {
    // Placeholder: Replace with actual Better Auth client call
    // const { data: session } = await authClient.getSession();
    
    const stored = getStoredSession();
    
    if (!stored) {
      return { session: null };
    }
    
    if (isSessionExpired(stored)) {
      clearStoredSession();
      return { session: null };
    }
    
    return { session: stored };
  } catch (error) {
    console.error('Get session error:', error);
    return {
      session: null,
      error: error instanceof Error ? error.message : 'Failed to get session',
    };
  }
}

/**
 * Get session synchronously (for client-side checks)
 */
export function getSessionSync(): UserSession | null {
  const stored = getStoredSession();
  
  if (!stored) {
    return null;
  }
  
  if (isSessionExpired(stored)) {
    clearStoredSession();
    return null;
  }
  
  return stored;
}

/**
 * Check if user is authenticated
 */
export async function isAuthenticated(): Promise<boolean> {
  const { session } = await getSession();
  return session !== null;
}

/**
 * Check if user is authenticated synchronously
 */
export function isAuthenticatedSync(): boolean {
  return getSessionSync() !== null;
}

// Export types for convenience
export type { UserSession, LoginCredentials, SignupCredentials };
