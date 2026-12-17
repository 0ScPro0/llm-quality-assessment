import { QueryClientProvider } from '@tanstack/react-query';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import { queryClient } from './queryClient';
import { AuthProvider } from './auth/AuthProvider';
import { GuestRoute, ProtectedRoute, RoleGuard, RoleHomeRedirect } from './auth/routeGuards';
import { AppShell } from './components/layout/AppShell';
import { LoginPage } from './pages/LoginPage';
import { RegisterPage } from './pages/RegisterPage';
import { TicketsPage } from './pages/TicketsPage';
import { TicketDetailPage } from './pages/TicketDetailPage';
import { NotFoundPage } from './pages/NotFoundPage';
import { AdminOverviewPage } from './pages/admin/AdminOverviewPage';
import { AdminTicketsPage } from './pages/admin/AdminTicketsPage';
import { AdminTicketPage } from './pages/admin/AdminTicketPage';

export function App() {
    return (
        <BrowserRouter>
            <QueryClientProvider client={queryClient}>
                <AuthProvider>
                    <Routes>
                        <Route path="/login" element={<GuestRoute />}>
                            <Route index element={<LoginPage />} />
                        </Route>
                        <Route path="/register" element={<GuestRoute />}>
                            <Route index element={<RegisterPage />} />
                        </Route>

                        <Route element={<ProtectedRoute />}>
                            <Route element={<AppShell />}>
                                <Route path="/" element={<RoleHomeRedirect />} />

                                <Route element={<RoleGuard roles={['client', 'operator']} />}>
                                    <Route path="/tickets" element={<TicketsPage />} />
                                    <Route
                                        path="/tickets/:ticketId"
                                        element={<TicketDetailPage />}
                                    />
                                </Route>

                                <Route element={<RoleGuard roles={['admin']} />}>
                                    <Route path="/admin" element={<AdminOverviewPage />} />
                                    <Route path="/admin/tickets" element={<AdminTicketsPage />} />
                                    <Route
                                        path="/admin/tickets/:ticketId"
                                        element={<AdminTicketPage />}
                                    />
                                </Route>

                                <Route path="*" element={<NotFoundPage />} />
                            </Route>
                        </Route>
                    </Routes>
                </AuthProvider>
            </QueryClientProvider>
        </BrowserRouter>
    );
}
