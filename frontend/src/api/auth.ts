import { apiRequest } from './client';
import type { AuthResponse, User } from './types';

export const authApi = {
    login(email: string, password: string): Promise<AuthResponse> {
        return apiRequest<AuthResponse>('/auth/login', {
            method: 'POST',
            body: { email, password },
            unauthenticated: true,
        });
    },

    register(name: string, email: string, password: string): Promise<AuthResponse> {
        return apiRequest<AuthResponse>('/auth/register', {
            method: 'POST',
            body: { name, email, password, role: 'client' },
            unauthenticated: true,
        });
    },

    me(): Promise<User> {
        return apiRequest<User>('/auth/me');
    },
};
