// @vitest-environment jsdom
import { cleanup, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, describe, expect, it } from 'vitest';
import type { Ticket } from '../../api/types';
import { TicketCard } from './TicketCard';

const ticket: Ticket = {
    id: 7,
    client_id: 1,
    operator_id: null,
    subject: 'Сбой входа',
    status: 'new',
    created_at: '2026-01-01T00:00:00Z',
    closed_at: null,
};

describe('TicketCard', () => {
    afterEach(() => {
        cleanup();
    });

    it('renders ticket information and status', () => {
        render(
            <MemoryRouter>
                <TicketCard ticket={ticket} basePath="/tickets" />
            </MemoryRouter>,
        );

        expect(screen.getByText('#7')).toBeTruthy();
        expect(screen.getByText('Сбой входа')).toBeTruthy();
        expect(screen.getByText('Новая')).toBeTruthy();
    });

    it('shows the assignee for assigned tickets', () => {
        const assigned: Ticket = { ...ticket, operator_id: 4 };
        render(
            <MemoryRouter>
                <TicketCard ticket={assigned} basePath="/tickets" />
            </MemoryRouter>,
        );

        expect(screen.getByText('Оператор #4')).toBeTruthy();
    });
});
