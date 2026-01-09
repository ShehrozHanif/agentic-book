/**
 * AuthProvider Component
 *
 * Provides authentication context to the application.
 * Per Constitution V: All chatbot interactions require authentication.
 */

import React, { useCallback, useEffect, useState } from 'react';
import {
  AuthContext,
  AuthContextType,
  AuthState,
  defaultAuthState,
  getAuthStatus,
  login as loginApi,
  logout as logoutApi,
  User,
} from '../services/auth';

interface AuthProviderProps {
  children: React.ReactNode;
}

/**
 * AuthProvider wraps the application and provides authentication state.
 *
 * Usage:
 * ```tsx
 * <AuthProvider>
 *   <App />
 * </AuthProvider>
 * ```
 */
export function AuthProvider({ children }: AuthProviderProps): JSX.Element {
  const [state, setState] = useState<AuthState>(defaultAuthState);

  // Check auth status on mount
  useEffect(() => {
    checkAuthStatus();
  }, []);

  const checkAuthStatus = useCallback(async () => {
    setState((prev) => ({ ...prev, loading: true, error: null }));

    try {
      const status = await getAuthStatus();

      if (status.authenticated && status.user_id) {
        setState({
          user: {
            userId: status.user_id,
            email: '', // Will be populated from full user data
            authenticated: true,
          },
          loading: false,
          error: null,
        });
      } else {
        setState({
          user: null,
          loading: false,
          error: null,
        });
      }
    } catch (error) {
      setState({
        user: null,
        loading: false,
        error: 'Failed to check authentication status',
      });
    }
  }, []);

  const login = useCallback(async (email: string, password: string): Promise<boolean> => {
    setState((prev) => ({ ...prev, loading: true, error: null }));

    try {
      const result = await loginApi(email, password);

      if (result.success && result.user_id) {
        setState({
          user: {
            userId: result.user_id,
            email,
            authenticated: true,
          },
          loading: false,
          error: null,
        });
        return true;
      } else {
        setState({
          user: null,
          loading: false,
          error: result.message || 'Login failed',
        });
        return false;
      }
    } catch (error) {
      setState({
        user: null,
        loading: false,
        error: 'Login failed',
      });
      return false;
    }
  }, []);

  const logout = useCallback(async () => {
    setState((prev) => ({ ...prev, loading: true }));

    try {
      await logoutApi();
    } finally {
      setState({
        user: null,
        loading: false,
        error: null,
      });
    }
  }, []);

  const contextValue: AuthContextType = {
    ...state,
    login,
    logout,
    checkAuthStatus,
  };

  return <AuthContext.Provider value={contextValue}>{children}</AuthContext.Provider>;
}

export default AuthProvider;
