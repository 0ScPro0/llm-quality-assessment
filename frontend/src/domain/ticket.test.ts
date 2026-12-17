import { describe, expect, it } from 'vitest';
import type { Ticket, User } from '../api/types';
import { ALLOWED_TRANSITIONS, canAcceptTicket, canSendMessage, getTicketActions } from './ticket';

const client: User = {
    id: 1,
    name: 'Клиент',
    email: 'client@example.com',
    role: 'client',
    created_at: '2026-01-01T00:00:00Z',
};

const operator: User = { ...client, id: 2, name: 'Оператор', role: 'operator' };
const admin: User = { ...client, id: 3, name: 'Админ', role: 'admin' };

function ticket(overrides: Partial<Ticket> = {}): Ticket {
    return {
        id: 10,
        client_id: client.id,
        operator_id: null,
        subject: 'Проблема',
        status: 'new',
        created_at: '2026-01-01T00:00:00Z',
        closed_at: null,
        ...overrides,
    };
}

describe('ticket domain', () => {
    it('mirrors backend status transitions', () => {
        expect(ALLOWED_TRANSITIONS.new).toEqual(['accepted']);
        expect(ALLOWED_TRANSITIONS.accepted).toEqual(['in_progress', 'waiting_client', 'resolved']);
        expect(ALLOWED_TRANSITIONS.resolved).toEqual(['closed', 'in_progress']);
        expect(ALLOWED_TRANSITIONS.closed).toEqual(['reopened']);
    });

    it('only shows acceptance to an operator for an unassigned new ticket', () => {
        expect(canAcceptTicket(ticket(), operator)).toBe(true);
        expect(canAcceptTicket(ticket(), client)).toBe(false);
        expect(canAcceptTicket(ticket({ operator_id: 99 }), operator)).toBe(false);
        expect(getTicketActions(ticket(), operator).map((action) => action.kind)).toEqual([
            'accept',
        ]);
    });

    it('limits client actions to confirmation and reopening', () => {
        expect(getTicketActions(ticket({ status: 'in_progress' }), client)).toEqual([]);
        expect(
            getTicketActions(ticket({ status: 'resolved' }), client).map((action) => action.status),
        ).toEqual(['closed']);
        expect(
            getTicketActions(ticket({ status: 'closed' }), client).map((action) => action.status),
        ).toEqual(['reopened']);
    });

    it('does not offer ACCEPTED to an admin when no operator is assigned', () => {
        const statuses = getTicketActions(ticket({ status: 'reopened' }), admin).map(
            (action) => action.status,
        );
        expect(statuses).toContain('in_progress');
        expect(statuses).not.toContain('accepted');
    });

    it('does not offer redundant ACCEPTED transitions after reopening', () => {
        const reopened: Ticket = ticket({ status: 'reopened', operator_id: operator.id });
        expect(getTicketActions(reopened, operator).map((action) => action.status)).toEqual([
            'in_progress',
        ]);
    });

    it('blocks messages on closed tickets and for unassigned operators', () => {
        expect(canSendMessage(ticket(), client)).toBe(true);
        expect(canSendMessage(ticket(), operator)).toBe(false);
        expect(canSendMessage(ticket({ operator_id: operator.id }), operator)).toBe(true);
        expect(
            canSendMessage(ticket({ status: 'closed', operator_id: operator.id }), operator),
        ).toBe(false);
        expect(canSendMessage(ticket(), admin)).toBe(false);
    });
});
