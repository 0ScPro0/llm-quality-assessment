import type { ButtonHTMLAttributes, ReactNode } from 'react';
import { Spinner } from './Spinner';

type ButtonVariant = 'primary' | 'secondary' | 'ghost' | 'danger';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
    variant?: ButtonVariant;
    loading?: boolean;
    fullWidth?: boolean;
    icon?: ReactNode;
}

export function Button({
    variant = 'primary',
    loading = false,
    fullWidth = false,
    icon,
    className = '',
    children,
    disabled,
    type = 'button',
    ...rest
}: ButtonProps) {
    return (
        <button
            {...rest}
            type={type}
            disabled={disabled || loading}
            className={`button button--${variant} ${fullWidth ? 'button--full' : ''} ${className}`.trim()}
        >
            {loading ? <Spinner size="small" /> : icon}
            <span>{children}</span>
        </button>
    );
}
