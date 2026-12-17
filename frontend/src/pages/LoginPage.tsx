import { useState, type FormEvent } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { ApiError } from '../api/client';
import { useAuth } from '../auth/AuthProvider';
import { AuthLayout } from '../components/layout/AuthLayout';
import { Button } from '../components/ui/Button';
import { TextField } from '../components/ui/Fields';
import { InlineError } from '../components/ui/InlineError';
import { toErrorMessage } from '../utils/errors';

export function LoginPage() {
    const { login } = useAuth();
    const navigate = useNavigate();
    const location = useLocation();
    const requestedFrom = (location.state as { from?: string } | null)?.from;
    const destination = requestedFrom && requestedFrom !== '/login' ? requestedFrom : '/';

    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState<string | null>(null);
    const [submitting, setSubmitting] = useState(false);

    const handleSubmit = async (event: FormEvent<HTMLFormElement>): Promise<void> => {
        event.preventDefault();
        setError(null);
        setSubmitting(true);
        try {
            await login(email.trim(), password);
            navigate(destination, { replace: true });
        } catch (cause) {
            setError(
                cause instanceof ApiError && cause.status === 401
                    ? 'Неверный email или пароль.'
                    : toErrorMessage(cause, 'Не удалось войти. Попробуйте позже.'),
            );
        } finally {
            setSubmitting(false);
        }
    };

    return (
        <AuthLayout
            title="Вход в систему"
            subtitle="Войдите, чтобы работать с обращениями и перепиской."
            footer={
                <>
                    Нет аккаунта? <Link to="/register">Зарегистрироваться как клиент</Link>
                </>
            }
        >
            <form className="auth-form" onSubmit={(event) => void handleSubmit(event)}>
                <TextField
                    label="Email"
                    type="email"
                    autoComplete="email"
                    required
                    value={email}
                    onChange={(event) => setEmail(event.target.value)}
                    placeholder="name@example.com"
                />
                <TextField
                    label="Пароль"
                    type="password"
                    autoComplete="current-password"
                    required
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    placeholder="••••••••"
                />
                <InlineError message={error} />
                <Button type="submit" fullWidth loading={submitting}>
                    Войти
                </Button>
            </form>
        </AuthLayout>
    );
}
