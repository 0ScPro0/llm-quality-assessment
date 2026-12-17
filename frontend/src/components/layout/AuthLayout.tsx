import type { ReactNode } from 'react';

interface AuthLayoutProps {
    title: string;
    subtitle: string;
    children: ReactNode;
    footer: ReactNode;
}

export function AuthLayout({ title, subtitle, children, footer }: AuthLayoutProps) {
    return (
        <main className="auth-page">
            <div className="auth-card">
                <div className="auth-card__brand">
                    <span className="brand__mark" aria-hidden="true">
                        QA
                    </span>
                    <span>
                        <strong>Поддержка</strong>
                        <small>Обращения и чат</small>
                    </span>
                </div>
                <h1>{title}</h1>
                <p className="auth-card__subtitle">{subtitle}</p>
                {children}
                <div className="auth-card__footer">{footer}</div>
            </div>
        </main>
    );
}
