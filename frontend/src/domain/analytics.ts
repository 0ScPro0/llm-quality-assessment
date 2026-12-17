import type { Ticket, TicketStatus } from '../api/types';
import { TICKET_STATUSES } from './ticket';

export interface OperatorTicketStats {
    operatorId: number;
    assigned: number;
    active: number;
    closed: number;
}

export interface TicketStats {
    total: number;
    active: number;
    closed: number;
    unassigned: number;
    byStatus: Record<TicketStatus, number>;
    operators: OperatorTicketStats[];
}

/** Operational counters only — no LLM scores or quality evaluation. */
export function computeTicketStats(tickets: readonly Ticket[]): TicketStats {
    const byStatus = Object.fromEntries(TICKET_STATUSES.map((status) => [status, 0])) as Record<
        TicketStatus,
        number
    >;

    const operators = new Map<number, OperatorTicketStats>();

    for (const ticket of tickets) {
        byStatus[ticket.status] += 1;

        if (ticket.operator_id !== null) {
            const stats = operators.get(ticket.operator_id) ?? {
                operatorId: ticket.operator_id,
                assigned: 0,
                active: 0,
                closed: 0,
            };
            stats.assigned += 1;
            if (ticket.status === 'closed') stats.closed += 1;
            else stats.active += 1;
            operators.set(ticket.operator_id, stats);
        }
    }

    return {
        total: tickets.length,
        active: tickets.filter((ticket) => ticket.status !== 'closed').length,
        closed: byStatus.closed,
        unassigned: tickets.filter((ticket) => ticket.operator_id === null).length,
        byStatus,
        operators: [...operators.values()].sort(
            (a, b) => b.assigned - a.assigned || a.operatorId - b.operatorId,
        ),
    };
}
