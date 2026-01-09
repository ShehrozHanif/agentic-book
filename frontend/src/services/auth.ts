/**
 * Authentication Service - Frontend
 *
 * Handles authentication state and API calls.
 * Per Constitution V: All chatbot interactions require authentication.
 */

import { createContext, useContext } from 'react';

// Types
export interface User {
  userId: string;
  email: string;
  authenticated: boolean;
}

export interface AuthState {
  user: User | null;
  loading: boolean;
  error: string | null;
}

export interface AuthContextType extends AuthState {
  login: (email: string, password: string) => Promise<boolean>;
  logout: () => Promise<void>;
  checkAuthStatus: () => Promise<void>;
}

// API base URL
const API_BASE = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';

/**
 * Check current authentication status
 */
export async function getAuthStatus(): Promise<{ authenticated: boolean; user_id: string | null }> {
  try {
    const response = await fetch(`${API_BASE}/auth/status`, {
      method: 'GET',
      credentials: 'include', // Include cookies
      headers: {
        'Content-Type': 'application/json',
      },
    });

    if (!response.ok) {
      return { authenticated: false, user_id: null };
    }

    return await response.json();
  } catch (error) {
    console.error('Auth status check failed:', error);
    return { authenticated: false, user_id: null };
  }
}

/**
 * Login with email and password
 */
export async function login(
  email: string,
  password: string
): Promise<{ success: boolean; message: string; user_id: string | null }> {
  try {
    const response = await fetch(`${API_BASE}/auth/login`, {
      method: 'POST',
      credentials: 'include',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, password }),
    });

    return await response.json();
  } catch (error) {
    console.error('Login failed:', error);
    return { success: false, message: 'Login failed', user_id: null };
  }
}

/**
 * Logout current user
 */
export async function logout(): Promise<{ success: boolean }> {
  try {
    const response = await fetch(`${API_BASE}/auth/logout`, {
      method: 'POST',
      credentials: 'include',
      headers: {
        'Content-Type': 'application/json',
      },
    });

    return await response.json();
  } catch (error) {
    console.error('Logout failed:', error);
    return { success: false };
  }
}

// Default auth state
export const defaultAuthState: AuthState = {
  user: null,
  loading: true,
  error: null,
};

// Auth context (to be used with React Context Provider)
export const AuthContext = createContext<AuthContextType | undefined>(undefined);

/**
 * Hook to access auth context
 */
export function useAuth(): AuthContextType {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}

/**
 * Check if user is authenticated
 */
export function isAuthenticated(authState: AuthState): boolean {
  return authState.user !== null && authState.user.authenticated;
}

/**
 * Auth gate - blocks chatbot access for unauthenticated users
 * Per Constitution V: No authentication = No routing = No agents
 */
export function requireAuth(authState: AuthState): void {
  if (!isAuthenticated(authState)) {
    throw new Error('Authentication required to access chatbot');
  }
}
