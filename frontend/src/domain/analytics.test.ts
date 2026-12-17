import { describe, expect, it } from 'vitest';
import type { Ticket } from '../api/types';
import { computeTicketStats } from './analytics';

function makeTicket(id: number, status: Ticket['status'], operatorId: number | null): Ticket {
    return {
        id,
        client_id: 100 + id,
        operator_id: operatorId,
        subject: `Тема ${id}`,
        status,
        created_at: '2026-01-01T00:00:00Z',
        closed_at: status === 'closed' ? '2026-01-02T00:00:00Z' : null,
    };
}

describe('computeTicketStats', () => {
    it('counts statuses and operator workloads', () => {
        const stats = computeTicketStats([
            makeTicket(1, 'new', null),
            makeTicket(2, 'in_progress', 7),
            makeTicket(3, 'closed', 7),
            makeTicket(4, 'closed', 8),
        ]);

        expect(stats.total).toBe(4);
        expect(stats.active).toBe(2);
        expect(stats.closed).toBe(2);
        expect(stats.unassigned).toBe(1);
        expect(stats.byStatus.closed).toBe(2);
        expect(stats.operators).toEqual([
            { operatorId: 7, assigned: 2, active: 1, closed: 1 },
            { operatorId: 8, assigned: 1, active: 0, closed: 1 },
        ]);
    });

    it('returns zeroed status counters for an empty list', () => {
        const stats = computeTicketStats([]);
        expect(stats.total).toBe(0);
        expect(stats.operators).toEqual([]);
        expect(Object.values(stats.byStatus)).toEqual([0, 0, 0, 0, 0, 0, 0]);
    });
});
