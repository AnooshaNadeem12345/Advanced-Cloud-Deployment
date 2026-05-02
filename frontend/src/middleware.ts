/**
 * Next.js Middleware
 * 
 * Handles route protection and authentication redirects.
 * Runs on the Edge runtime for optimal performance.
 */

import { NextResponse } from 'next/server';
import type { NextRequest } from 'next/server';

/**
 * Public routes that don't require authentication
 */
const PUBLIC_ROUTES = ['/login', '/signup', '/'];

/**
 * Auth routes (redirect to /tasks if already authenticated)
 */
const AUTH_ROUTES = ['/login', '/signup'];

/**
 * Protected routes that require authentication
 */
const PROTECTED_ROUTES = ['/tasks'];

/**
 * API routes pattern
 */
const API_ROUTES = ['/api/'];

/**
 * Check if a path matches a route pattern
 */
function matchesRoute(path: string, routes: string[]): boolean {
  return routes.some((route) => {
    if (route.endsWith('/')) {
      return path.startsWith(route);
    }
    return path === route || path.startsWith(route + '/');
  });
}

/**
 * Get authentication status from cookies
 *
 * In production, this would verify a session token.
 * For now, we check for the presence of an auth cookie.
 */
function isAuthenticated(request: NextRequest): boolean {
  const sessionCookie = request.cookies.get('auth_session');
  const hasSession = request.cookies.get('better-auth.session_token');

  // Check for either cookie - cookies return undefined if not found
  return !!sessionCookie || !!hasSession;
}

/**
 * Middleware function
 */
export function middleware(request: NextRequest): NextResponse {
  const { pathname } = request.nextUrl;
  
  // Skip middleware for API routes, static files, and favicons
  if (
    matchesRoute(pathname, API_ROUTES) ||
    pathname.includes('.') ||
    pathname.startsWith('/_next') ||
    pathname.startsWith('/favicon.ico')
  ) {
    return NextResponse.next();
  }
  
  const isAuth = isAuthenticated(request);
  // eslint-disable-next-line @typescript-eslint/no-unused-vars
  const isPublicRoute = matchesRoute(pathname, PUBLIC_ROUTES);
  const isAuthRoute = matchesRoute(pathname, AUTH_ROUTES);
  const isProtectedRoute = matchesRoute(pathname, PROTECTED_ROUTES);
  
  // Redirect authenticated users away from auth pages
  if (isAuth && isAuthRoute) {
    const tasksUrl = new URL('/tasks', request.url);
    return NextResponse.redirect(tasksUrl);
  }
  
  // Redirect unauthenticated users to login for protected routes
  if (!isAuth && isProtectedRoute) {
    const loginUrl = new URL('/login', request.url);
    loginUrl.searchParams.set('callbackUrl', pathname);
    return NextResponse.redirect(loginUrl);
  }
  
  // Allow access to public routes and authenticated protected routes
  return NextResponse.next();
}

/**
 * Configure which routes the middleware runs on
 */
export const config = {
  matcher: [
    /*
     * Match all request paths except:
     * - _next/static (static files)
     * - _next/image (image optimization files)
     * - favicon.ico (favicon file)
     * - public files (robots.txt, sitemap.xml, etc.)
     */
    '/((?!_next/static|_next/image|favicon.ico|.*\\.(?:svg|png|jpg|jpeg|gif|webp)$).*)',
  ],
};
