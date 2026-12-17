import type { Ticket, TicketStatus, User } from '../api/types';

export const TICKET_STATUSES: readonly TicketStatus[] = [
    'new',
    'accepted',
    'in_progress',
    'waiting_client',
    'resolved',
    'closed',
    'reopened',
] as const;

export const STATUS_LABELS: Record<TicketStatus, string> = {
    new: 'Новая',
    accepted: 'Принята',
    in_progress: 'В работе',
    waiting_client: 'Ожидание клиента',
    resolved: 'Решена оператором',
    closed: 'Закрыта',
    reopened: 'Открыта повторно',
};

/** Mirrors backend TicketService.ALLOWED_TRANSITIONS. The server remains authoritative. */
export const ALLOWED_TRANSITIONS: Record<TicketStatus, readonly TicketStatus[]> = {
    new: ['accepted'],
    accepted: ['in_progress', 'waiting_client', 'resolved'],
    in_progress: ['waiting_client', 'resolved'],
    waiting_client: ['in_progress', 'resolved'],
    resolved: ['closed', 'in_progress'],
    closed: ['reopened'],
    reopened: ['in_progress', 'accepted'],
};

const ACTION_LABELS: Record<TicketStatus, string> = {
    new: 'В очередь',
    accepted: 'Принять',
    in_progress: 'В работе',
    waiting_client: 'Ожидать клиента',
    resolved: 'Пометить решённым',
    closed: 'Закрыть',
    reopened: 'Открыть повторно',
};

export type TicketActionKind = 'accept' | 'status';
export type ActionTone = 'primary' | 'secondary' | 'danger';

export interface TicketAction {
    id: string;
    label: string;
    kind: TicketActionKind;
    status?: TicketStatus;
    tone: ActionTone;
}

export function getAllowedTransitions(status: TicketStatus): readonly TicketStatus[] {
    return ALLOWED_TRANSITIONS[status] ?? [];
}

export function canAcceptTicket(ticket: Ticket, user: User): boolean {
    return user.role === 'operator' && ticket.status === 'new' && ticket.operator_id === null;
}

export function canSendMessage(ticket: Ticket, user: User): boolean {
    if (ticket.status === 'closed') return false;
    if (user.role === 'client') return ticket.client_id === user.id;
    if (user.role === 'operator') return ticket.operator_id === user.id;
    return false;
}

export function needsOperatorAssignment(ticket: Ticket): boolean {
    return ticket.operator_id === null && ticket.status !== 'new';
}

function statusAction(status: TicketStatus): TicketAction {
    const tone: ActionTone =
        status === 'closed' ? 'danger' : status === 'resolved' ? 'primary' : 'secondary';
    return {
        id: `status-${status}`,
        label: ACTION_LABELS[status],
        kind: 'status',
        status,
        tone,
    };
}

/** Actions we intentionally expose per role; the backend validates every transition. */
export function getTicketActions(ticket: Ticket, user: User): TicketAction[] {
    if (user.role === 'client') {
        if (ticket.status === 'resolved') {
            return [
                {
                    id: 'status-closed',
                    label: 'Подтвердить решение',
                    kind: 'status',
                    status: 'closed',
                    tone: 'primary',
                },
            ];
        }
        if (ticket.status === 'closed') {
            return [
                {
                    id: 'status-reopened',
                    label: 'Открыть повторно',
                    kind: 'status',
                    status: 'reopened',
                    tone: 'secondary',
                },
            ];
        }
        return [];
    }

    if (user.role === 'operator') {
        if (canAcceptTicket(ticket, user)) {
            return [
                {
                    id: 'accept',
                    label: 'Принять в работу',
                    kind: 'accept',
                    tone: 'primary',
                },
            ];
        }
        if (ticket.operator_id !== user.id) return [];
        return getAllowedTransitions(ticket.status)
            .filter((status) => status !== 'accepted')
            .map(statusAction);
    }

    if (user.role === 'admin') {
        // ACCEPTED is only offered through the explicit acceptance action.
        return getAllowedTransitions(ticket.status)
            .filter((status) => status !== 'accepted')
            .map(statusAction);
    }

    return [];
}
