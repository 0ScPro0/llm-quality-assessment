import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import type { TicketStatus } from '../../api/types';
import { Button } from '../../components/ui/Button';
import { EmptyState } from '../../components/ui/EmptyState';
import { InlineError } from '../../components/ui/InlineError';
import { formatDateTime } from '../../domain/format';
import { STATUS_LABELS, TICKET_STATUSES } from '../../domain/ticket';
import { useAdminTickets } from '../../hooks/useTickets';
import { StatusBadge } from '../../components/ui/StatusBadge';
import { toErrorMessage } from '../../utils/errors';

export function AdminTicketsPage() {
    const query = useAdminTickets();
    const [searchParams, setSearchParams] = useSearchParams();
    const [search, setSearch] = useState('');

    const rawStatus = searchParams.get('status');
    const statusFilter = TICKET_STATUSES.includes(rawStatus as TicketStatus)
        ? (rawStatus as TicketStatus)
        : '';
    const rawOperator = searchParams.get('operator');
    const operatorFilter = rawOperator && /^\d+$/.test(rawOperator) ? Number(rawOperator) : null;
    const rawFrom = searchParams.get('from');
    const fromDate = rawFrom && /^\d{4}-\d{2}-\d{2}$/.test(rawFrom) ? rawFrom : '';
    const rawTo = searchParams.get('to');
    const toDate = rawTo && /^\d{4}-\d{2}-\d{2}$/.test(rawTo) ? rawTo : '';

    const tickets = query.data ?? [];
    const operatorIds = [
        ...new Set(
            tickets.map((ticket) => ticket.operator_id).filter((id): id is number => id !== null),
        ),
    ].sort((a, b) => a - b);

    const normalizedSearch = search.trim().toLowerCase();
    const visibleTickets = tickets.filter((ticket) => {
        if (statusFilter && ticket.status !== statusFilter) return false;
        if (operatorFilter !== null && ticket.operator_id !== operatorFilter) return false;
        if (fromDate && ticket.created_at.slice(0, 10) < fromDate) return false;
        if (toDate && ticket.created_at.slice(0, 10) > toDate) return false;
        if (
            normalizedSearch &&
            !`${ticket.id} ${ticket.subject} ${ticket.client_id}`
                .toLowerCase()
                .includes(normalizedSearch)
        ) {
            return false;
        }
        return true;
    });

    const updateParam = (key: string, value: string): void => {
        const next = new URLSearchParams(searchParams);
        if (value) next.set(key, value);
        else next.delete(key);
        setSearchParams(next, { replace: true });
    };

    return (
        <div className="page">
            <div className="page-header">
                <div>
                    <h1>Все обращения</h1>
                    <p className="page-header__subtitle">
                        Просмотр диалогов и статусов всех заявок в системе.
                    </p>
                </div>
                <Button
                    variant="ghost"
                    icon={<span aria-hidden="true">↻</span>}
                    onClick={() => void query.refetch()}
                >
                    Обновить
                </Button>
            </div>

            <div className="toolbar">
                <input
                    className="toolbar__search"
                    type="search"
                    value={search}
                    onChange={(event) => setSearch(event.target.value)}
                    placeholder="Номер, тема или ID клиента"
                    aria-label="Поиск обращений"
                />
                <select
                    className="toolbar__select"
                    value={statusFilter}
                    onChange={(event) => updateParam('status', event.target.value)}
                    aria-label="Фильтр по статусу"
                >
                    <option value="">Все статусы</option>
                    {TICKET_STATUSES.map((status) => (
                        <option key={status} value={status}>
                            {STATUS_LABELS[status]}
                        </option>
                    ))}
                </select>
                <select
                    className="toolbar__select"
                    value={operatorFilter ?? ''}
                    onChange={(event) => updateParam('operator', event.target.value)}
                    aria-label="Фильтр по оператору"
                >
                    <option value="">Все операторы</option>
                    {operatorIds.map((id) => (
                        <option key={id} value={id}>
                            Оператор #{id}
                        </option>
                    ))}
                </select>
                <input
                    className="toolbar__date"
                    type="date"
                    value={fromDate}
                    onChange={(event) => updateParam('from', event.target.value)}
                    aria-label="От даты"
                />
                <input
                    className="toolbar__date"
                    type="date"
                    value={toDate}
                    onChange={(event) => updateParam('to', event.target.value)}
                    aria-label="До даты"
                />
            </div>

            {query.isPending && (
                <div className="card loading-card" role="status">
                    Загрузка обращений…
                </div>
            )}
            {query.isError && (
                <div className="card notice-card">
                    <h2>Не удалось загрузить обращения</h2>
                    <InlineError message={toErrorMessage(query.error)} />
                    <Button variant="secondary" onClick={() => void query.refetch()}>
                        Повторить
                    </Button>
                </div>
            )}

            {query.isSuccess && (
                <>
                    <p className="table-caption">
                        Показано {visibleTickets.length} из {tickets.length}
                    </p>
                    {visibleTickets.length === 0 ? (
                        <EmptyState
                            title="Обращений не найдено"
                            description="Измените фильтры или поисковый запрос."
                        />
                    ) : (
                        <div className="table-wrapper">
                            <table className="data-table">
                                <thead>
                                    <tr>
                                        <th>№</th>
                                        <th>Тема</th>
                                        <th>Статус</th>
                                        <th>Клиент</th>
                                        <th>Оператор</th>
                                        <th>Создано</th>
                                        <th>
                                            <span className="visually-hidden">Действие</span>
                                        </th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {visibleTickets.map((ticket) => (
                                        <tr key={ticket.id}>
                                            <td className="data-table__id">#{ticket.id}</td>
                                            <td>
                                                <Link
                                                    className="table-link"
                                                    to={`/admin/tickets/${ticket.id}`}
                                                >
                                                    {ticket.subject}
                                                </Link>
                                            </td>
                                            <td>
                                                <StatusBadge status={ticket.status} />
                                            </td>
                                            <td>#{ticket.client_id}</td>
                                            <td>
                                                {ticket.operator_id === null
                                                    ? '—'
                                                    : `#${ticket.operator_id}`}
                                            </td>
                                            <td>{formatDateTime(ticket.created_at)}</td>
                                            <td>
                                                <Link
                                                    className="text-link"
                                                    to={`/admin/tickets/${ticket.id}`}
                                                >
                                                    Открыть →
                                                </Link>
                                            </td>
                                        </tr>
                                    ))}
                                </tbody>
                            </table>
                        </div>
                    )}
                </>
            )}
        </div>
    );
}
