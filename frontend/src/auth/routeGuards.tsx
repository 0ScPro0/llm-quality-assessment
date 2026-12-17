import { Navigate, Outlet, useLocation } from 'react-router-dom';
import type { UserRole } from '../api/types';
import { FullPageLoader } from '../components/ui/FullPageLoader';
import { useAuth } from './AuthProvider';

export function ProtectedRoute() {
    const { status } = useAuth();
    const location = useLocation();

    if (status === 'loading') return <FullPageLoader />;
    if (status === 'anonymous') {
        return (
            <Navigate
                to="/login"
                replace
                state={{ from: `${location.pathname}${location.search}` }}
            />
        );
    }
    return <Outlet />;
}

export function GuestRoute() {
    const { status } = useAuth();
    if (status === 'loading') return <FullPageLoader />;
    if (status === 'authenticated') return <Navigate to="/" replace />;
    return <Outlet />;
}

export function RoleGuard({ roles }: { roles: readonly UserRole[] }) {
    const { user } = useAuth();
    if (!user || !roles.includes(user.role)) {
        return (
            <div className="card notice-card">
                <h2>Недостаточно прав</h2>
                <p>Эта страница недоступна для вашей роли.</p>
            </div>
        );
    }
    return <Outlet />;
}

export function RoleHomeRedirect() {
    const { user } = useAuth();
    return <Navigate to={user?.role === 'admin' ? '/admin' : '/tickets'} replace />;
}
