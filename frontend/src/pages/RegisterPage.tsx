import { useState, type FormEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthProvider';
import { AuthLayout } from '../components/layout/AuthLayout';
import { Button } from '../components/ui/Button';
import { TextField } from '../components/ui/Fields';
import { InlineError } from '../components/ui/InlineError';
import { toErrorMessage } from '../utils/errors';

export function RegisterPage() {
    const { register } = useAuth();
    const navigate = useNavigate();

    const [name, setName] = useState('');
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [confirmPassword, setConfirmPassword] = useState('');
    const [error, setError] = useState<string | null>(null);
    const [submitting, setSubmitting] = useState(false);

    const handleSubmit = async (event: FormEvent<HTMLFormElement>): Promise<void> => {
        event.preventDefault();
        if (password !== confirmPassword) {
            setError('Пароли не совпадают.');
            return;
        }

        setError(null);
        setSubmitting(true);
        try {
            await register(name.trim(), email.trim(), password);
            navigate('/tickets', { replace: true });
        } catch (cause) {
            setError(toErrorMessage(cause, 'Не удалось зарегистрироваться.'));
        } finally {
            setSubmitting(false);
        }
    };

    return (
        <AuthLayout
            title="Регистрация клиента"
            subtitle="Создайте аккаунт, чтобы отправлять обращения и общаться с оператором."
            footer={
                <>
                    Уже есть аккаунт? <Link to="/login">Войти</Link>
                </>
            }
        >
            <form className="auth-form" onSubmit={(event) => void handleSubmit(event)}>
                <TextField
                    label="Имя"
                    autoComplete="name"
                    required
                    maxLength={255}
                    value={name}
                    onChange={(event) => setName(event.target.value)}
                />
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
                    autoComplete="new-password"
                    required
                    minLength={8}
                    maxLength={128}
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    hint="Не менее 8 символов"
                />
                <TextField
                    label="Повторите пароль"
                    type="password"
                    autoComplete="new-password"
                    required
                    minLength={8}
                    value={confirmPassword}
                    onChange={(event) => setConfirmPassword(event.target.value)}
                />
                <InlineError message={error} />
                <Button type="submit" fullWidth loading={submitting}>
                    Создать аккаунт
                </Button>
            </form>
        </AuthLayout>
    );
}
