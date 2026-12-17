import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import { useAuth } from '../../auth/AuthProvider';
import { Icon } from '../ui/Icon';
import { Button } from '../ui/Button';

const ROLE_LABELS = {
    client: 'Клиент',
    operator: 'Оператор',
    admin: 'Администратор',
} as const;

export function AppShell() {
    const { user, logout } = useAuth();
    const navigate = useNavigate();

    const navItems =
        user?.role === 'admin'
            ? [
                  { to: '/admin', label: 'Обзор', icon: 'chart' as const, end: true },
                  {
                      to: '/admin/tickets',
                      label: 'Все обращения',
                      icon: 'list' as const,
                      end: false,
                  },
              ]
            : [{ to: '/tickets', label: 'Обращения', icon: 'chat' as const, end: true }];

    const handleLogout = (): void => {
        logout();
        navigate('/login', { replace: true });
    };

    return (
        <div className="app-shell">
            <header className="app-header">
                <div className="app-header__inner">
                    <NavLink to="/" className="brand" aria-label="На главную">
                        <span className="brand__mark" aria-hidden="true">
                            QA
                        </span>
                        <span className="brand__text">
                            <strong>Поддержка</strong>
                            <small>Обращения и чат</small>
                        </span>
                    </NavLink>

                    <nav className="app-nav" aria-label="Основная навигация">
                        {navItems.map((item) => (
                            <NavLink
                                key={item.to}
                                to={item.to}
                                end={item.end}
                                className={({ isActive }) =>
                                    `app-nav__link ${isActive ? 'app-nav__link--active' : ''}`
                                }
                            >
                                <Icon name={item.icon} size={16} />
                                {item.label}
                            </NavLink>
                        ))}
                    </nav>

                    <div className="app-header__user">
                        <div className="user-chip">
                            <span className="user-chip__name">{user?.name}</span>
                            <span className="user-chip__role">
                                {user ? ROLE_LABELS[user.role] : ''}
                            </span>
                        </div>
                        <Button
                            variant="ghost"
                            onClick={handleLogout}
                            icon={<Icon name="logout" size={16} />}
                            aria-label="Выйти"
                        >
                            <span className="hide-on-small">Выйти</span>
                        </Button>
                    </div>
                </div>
            </header>

            <main className="app-main">
                <Outlet />
            </main>
        </div>
    );
}
