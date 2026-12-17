import { Link } from 'react-router-dom';
import type { Ticket } from '../../api/types';
import { formatDateTime } from '../../domain/format';
import { Button } from '../ui/Button';
import { StatusBadge } from '../ui/StatusBadge';
import { Icon } from '../ui/Icon';

interface TicketCardProps {
    ticket: Ticket;
    basePath?: string;
    onAccept?: (ticket: Ticket) => void;
    accepting?: boolean;
}

export function TicketCard({
    ticket,
    basePath = '/tickets',
    onAccept,
    accepting = false,
}: TicketCardProps) {
    return (
        <article className="ticket-card">
            <div className="ticket-card__main">
                <div className="ticket-card__topline">
                    <span className="ticket-card__id">#{ticket.id}</span>
                    <StatusBadge status={ticket.status} />
                </div>
                <Link className="ticket-card__title" to={`${basePath}/${ticket.id}`}>
                    {ticket.subject}
                </Link>
                <p className="ticket-card__meta">
                    Создано: {formatDateTime(ticket.created_at)}
                    {ticket.closed_at && ` · Закрыто: ${formatDateTime(ticket.closed_at)}`}
                </p>
            </div>

            <div className="ticket-card__side">
                <span className="ticket-card__assignee">
                    {ticket.operator_id === null
                        ? 'Оператор не назначен'
                        : `Оператор #${ticket.operator_id}`}
                </span>
                <div className="ticket-card__actions">
                    {onAccept && (
                        <Button
                            loading={accepting}
                            icon={<Icon name="check" size={16} />}
                            onClick={() => onAccept(ticket)}
                        >
                            Принять
                        </Button>
                    )}
                    <Link className="text-link" to={`${basePath}/${ticket.id}`}>
                        Открыть <span aria-hidden="true">→</span>
                    </Link>
                </div>
            </div>
        </article>
    );
}
