import { Link } from 'react-router-dom';
import type { Ticket } from '../../api/types';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { InlineError } from '../../components/ui/InlineError';
import { Icon } from '../../components/ui/Icon';
import { computeTicketStats } from '../../domain/analytics';
import { formatDateTime } from '../../domain/format';
import { STATUS_LABELS, TICKET_STATUSES } from '../../domain/ticket';
import { useAdminTickets } from '../../hooks/useTickets';
import { toErrorMessage } from '../../utils/errors';

const STATUS_TONES: Record<string, string> = {
    new: 'info',
    accepted: 'info',
    in_progress: 'accent',
    waiting_client: 'warning',
    resolved: 'success',
    closed: 'neutral',
    reopened: 'danger',
};

export function AdminOverviewPage() {
    const query = useAdminTickets();

    return (
        <div className="page">
            <div className="page-header">
                <div>
                    <h1>Обзор обращений</h1>
                    <p className="page-header__subtitle">
                        Оперативные показатели по заявкам. Данные обновляются автоматически.
                    </p>
                </div>
                <Link to="/admin/tickets" className="button button--secondary">
                    <Icon name="list" size={16} />
                    <span>Все обращения</span>
                </Link>
            </div>

            {query.isPending && (
                <div className="card loading-card" role="status">
                    Загрузка сводки…
                </div>
            )}

            {query.isError && (
                <div className="card notice-card">
                    <h2>Не удалось загрузить сводку</h2>
                    <InlineError message={toErrorMessage(query.error)} />
                    <Button variant="secondary" onClick={() => void query.refetch()}>
                        Повторить
                    </Button>
                </div>
            )}

            {query.isSuccess && (
                <OverviewContent tickets={query.data} updatedAt={query.dataUpdatedAt} />
            )}
        </div>
    );
}

function OverviewContent({ tickets, updatedAt }: { tickets: Ticket[]; updatedAt: number }) {
    const stats = computeTicketStats(tickets);

    const cards = [
        { label: 'Всего обращений', value: stats.total, tone: 'accent' },
        { label: 'Активных', value: stats.active, tone: 'info' },
        { label: 'Закрытых', value: stats.closed, tone: 'success' },
        { label: 'Без оператора', value: stats.unassigned, tone: 'warning' },
    ];

    const maxStatusCount = Math.max(1, ...TICKET_STATUSES.map((status) => stats.byStatus[status]));
    const maxOperatorCount = Math.max(1, ...stats.operators.map((operator) => operator.assigned));

    return (
        <>
            <div className="metric-grid">
                {cards.map((card) => (
                    <div className={`metric-card metric-card--${card.tone}`} key={card.label}>
                        <span className="metric-card__label">{card.label}</span>
                        <strong className="metric-card__value">{card.value}</strong>
                    </div>
                ))}
            </div>

            <div className="admin-grid">
                <section className="card" aria-labelledby="status-distribution-title">
                    <div className="card__header">
                        <div>
                            <h2 id="status-distribution-title">Распределение по статусам</h2>
                            <p>Нажмите на статус, чтобы открыть отфильтрованный список.</p>
                        </div>
                    </div>
                    <div className="card__body">
                        <div className="bar-list">
                            {TICKET_STATUSES.map((status) => (
                                <Link
                                    key={status}
                                    className="bar-row"
                                    to={`/admin/tickets?status=${status}`}
                                >
                                    <span className="bar-row__label">{STATUS_LABELS[status]}</span>
                                    <span className="bar-row__track">
                                        <span
                                            className={`bar-row__fill bar-row__fill--${STATUS_TONES[status]}`}
                                            style={{
                                                width: `${(stats.byStatus[status] / maxStatusCount) * 100}%`,
                                            }}
                                        />
                                    </span>
                                    <strong className="bar-row__value">
                                        {stats.byStatus[status]}
                                    </strong>
                                </Link>
                            ))}
                        </div>
                    </div>
                </section>

                <section className="card" aria-labelledby="operators-title">
                    <div className="card__header">
                        <div>
                            <h2 id="operators-title">Обращения по операторам</h2>
                            <p>Количество назначенных, активных и закрытых заявок.</p>
                        </div>
                    </div>
                    <div className="card__body">
                        {stats.operators.length === 0 ? (
                            <EmptyState
                                title="Назначений пока нет"
                                description="Операторы появятся здесь после принятия первой заявки."
                            />
                        ) : (
                            <div className="operator-bars">
                                {stats.operators.map((operator) => (
                                    <Link
                                        key={operator.operatorId}
                                        className="operator-bar"
                                        to={`/admin/tickets?operator=${operator.operatorId}`}
                                    >
                                        <span className="operator-bar__name">
                                            Оператор #{operator.operatorId}
                                        </span>
                                        <span className="operator-bar__track">
                                            <span
                                                className="operator-bar__fill"
                                                style={{
                                                    width: `${(operator.assigned / maxOperatorCount) * 100}%`,
                                                }}
                                            />
                                        </span>
                                        <span className="operator-bar__values">
                                            <strong>{operator.assigned}</strong>
                                            <small>
                                                {operator.active} активн. · {operator.closed}{' '}
                                                закрыто
                                            </small>
                                        </span>
                                    </Link>
                                ))}
                            </div>
                        )}
                    </div>
                </section>
            </div>

            <p className="page-footer-note">
                Обновлено: {formatDateTime(new Date(updatedAt).toISOString())} · Показаны все
                загруженные обращения (не более 5 000).
            </p>
        </>
    );
}
