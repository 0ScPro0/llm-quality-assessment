import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import type { Ticket, TicketStatus } from '../api/types';
import { useAuth } from '../auth/AuthProvider';
import { Button } from '../components/ui/Button';
import { EmptyState } from '../components/ui/EmptyState';
import { InlineError } from '../components/ui/InlineError';
import { Icon } from '../components/ui/Icon';
import { CreateTicketDialog } from '../components/tickets/CreateTicketDialog';
import { TicketCard } from '../components/tickets/TicketCard';
import { STATUS_LABELS, TICKET_STATUSES } from '../domain/ticket';
import { useAcceptTicketMutation } from '../hooks/useTicketMutations';
import { useTickets } from '../hooks/useTickets';
import { optionalErrorMessage, toErrorMessage } from '../utils/errors';

export function TicketsPage() {
    const { user } = useAuth();
    const navigate = useNavigate();
    const isOperator = user?.role === 'operator';

    const [view, setView] = useState<'queue' | 'mine'>('queue');
    const [statusFilter, setStatusFilter] = useState<TicketStatus | ''>('');
    const [search, setSearch] = useState('');
    const [dialogOpen, setDialogOpen] = useState(false);

    const acceptMutation = useAcceptTicketMutation();
    const listStatus: TicketStatus | undefined =
        isOperator && view === 'queue' ? 'new' : statusFilter || undefined;
    const query = useTickets(listStatus ? { status: listStatus } : {});

    const tickets = query.data ?? [];
    const normalizedSearch = search.trim().toLowerCase();
    const visibleTickets = normalizedSearch
        ? tickets.filter((ticket) =>
              `${ticket.id} ${ticket.subject}`.toLowerCase().includes(normalizedSearch),
          )
        : tickets;

    const statusOptions = isOperator
        ? TICKET_STATUSES.filter((status) => status !== 'new')
        : TICKET_STATUSES;

    const handleAccept = async (ticket: Ticket): Promise<void> => {
        acceptMutation.reset();
        try {
            await acceptMutation.mutateAsync(ticket.id);
        } catch {
            // Rendered below the filters.
        }
    };

    return (
        <div className="page">
            <div className="page-header">
                <div>
                    <h1>{isOperator ? 'Обращения' : 'Мои обращения'}</h1>
                    <p className="page-header__subtitle">
                        {isOperator
                            ? 'Принимайте новые заявки и работайте с назначенными обращениями.'
                            : 'Создавайте обращения и следите за их статусом.'}
                    </p>
                </div>
                {!isOperator && (
                    <Button
                        icon={<Icon name="plus" size={16} />}
                        onClick={() => setDialogOpen(true)}
                    >
                        Новое обращение
                    </Button>
                )}
            </div>

            {isOperator && (
                <div className="tabs" role="tablist" aria-label="Раздел обращений">
                    <button
                        type="button"
                        role="tab"
                        aria-selected={view === 'queue'}
                        className={`tabs__button ${view === 'queue' ? 'tabs__button--active' : ''}`}
                        onClick={() => setView('queue')}
                    >
                        Очередь
                    </button>
                    <button
                        type="button"
                        role="tab"
                        aria-selected={view === 'mine'}
                        className={`tabs__button ${view === 'mine' ? 'tabs__button--active' : ''}`}
                        onClick={() => setView('mine')}
                    >
                        Мои обращения
                    </button>
                </div>
            )}

            <div className="toolbar">
                <input
                    className="toolbar__search"
                    type="search"
                    value={search}
                    onChange={(event) => setSearch(event.target.value)}
                    placeholder="Поиск по номеру или теме"
                    aria-label="Поиск обращений"
                />
                {(!isOperator || view === 'mine') && (
                    <select
                        className="toolbar__select"
                        value={statusFilter}
                        onChange={(event) =>
                            setStatusFilter(event.target.value as TicketStatus | '')
                        }
                        aria-label="Фильтр по статусу"
                    >
                        <option value="">Все статусы</option>
                        {statusOptions.map((status) => (
                            <option key={status} value={status}>
                                {STATUS_LABELS[status]}
                            </option>
                        ))}
                    </select>
                )}
                <Button
                    variant="ghost"
                    onClick={() => void query.refetch()}
                    icon={<Icon name="refresh" size={16} />}
                >
                    Обновить
                </Button>
            </div>

            <InlineError message={optionalErrorMessage(acceptMutation.error)} />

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

            {query.isSuccess && visibleTickets.length === 0 && (
                <EmptyState
                    title={normalizedSearch ? 'Ничего не найдено' : 'Обращений пока нет'}
                    description={
                        normalizedSearch
                            ? 'Попробуйте изменить поисковый запрос или фильтр.'
                            : isOperator && view === 'queue'
                              ? 'Новые обращения появятся здесь, как только клиент создаст заявку.'
                              : 'Создайте новое обращение, чтобы начать переписку.'
                    }
                />
            )}

            {visibleTickets.length > 0 && (
                <div className="ticket-list">
                    {visibleTickets.map((ticket) => (
                        <TicketCard
                            key={ticket.id}
                            ticket={ticket}
                            onAccept={
                                isOperator && view === 'queue'
                                    ? (item) => void handleAccept(item)
                                    : undefined
                            }
                            accepting={
                                acceptMutation.isPending && acceptMutation.variables === ticket.id
                            }
                        />
                    ))}
                </div>
            )}

            <CreateTicketDialog
                open={dialogOpen}
                onClose={() => setDialogOpen(false)}
                onCreated={(ticket) => {
                    setDialogOpen(false);
                    navigate(`/tickets/${ticket.id}`);
                }}
            />
        </div>
    );
}
