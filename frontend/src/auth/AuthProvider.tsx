import {
    createContext,
    useCallback,
    useContext,
    useEffect,
    useMemo,
    useState,
    type ReactNode,
} from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { authApi } from '../api/auth';
import { setUnauthorizedHandler } from '../api/client';
import type { User } from '../api/types';
import { clearAccessToken, getAccessToken, saveAccessToken } from './tokenStorage';

type AuthStatus = 'loading' | 'authenticated' | 'anonymous';

interface AuthContextValue {
    user: User | null;
    status: AuthStatus;
    login: (email: string, password: string) => Promise<void>;
    register: (name: string, email: string, password: string) => Promise<void>;
    logout: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
    const queryClient = useQueryClient();
    const [user, setUser] = useState<User | null>(null);
    const [status, setStatus] = useState<AuthStatus>('loading');

    useEffect(() => {
        let cancelled = false;
        const token = getAccessToken();

        if (!token) {
            setStatus('anonymous');
            return;
        }

        void authApi
            .me()
            .then((currentUser) => {
                if (cancelled) return;
                setUser(currentUser);
                setStatus('authenticated');
            })
            .catch(() => {
                if (cancelled) return;
                clearAccessToken();
                setUser(null);
                setStatus('anonymous');
            });

        return () => {
            cancelled = true;
        };
    }, []);

    useEffect(() => {
        setUnauthorizedHandler(() => {
            clearAccessToken();
            setUser(null);
            setStatus('anonymous');
            queryClient.clear();
        });
        return () => setUnauthorizedHandler(null);
    }, [queryClient]);

    const login = useCallback(async (email: string, password: string) => {
        const response = await authApi.login(email, password);
        saveAccessToken(response.token.access_token);
        setUser(response.user);
        setStatus('authenticated');
    }, []);

    const register = useCallback(async (name: string, email: string, password: string) => {
        const response = await authApi.register(name, email, password);
        saveAccessToken(response.token.access_token);
        setUser(response.user);
        setStatus('authenticated');
    }, []);

    const logout = useCallback(() => {
        clearAccessToken();
        setUser(null);
        setStatus('anonymous');
        queryClient.clear();
    }, [queryClient]);

    const value = useMemo<AuthContextValue>(
        () => ({ user, status, login, register, logout }),
        [user, status, login, register, logout],
    );

    return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
    const context = useContext(AuthContext);
    if (!context) throw new Error('useAuth must be used inside AuthProvider');
    return context;
}
