// @vitest-environment jsdom
import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import type { TicketStatus } from '../../api/types';
import type { TicketAction } from '../../domain/ticket';
import { StatusPanel } from './StatusPanel';

describe('StatusPanel', () => {
    afterEach(() => {
        cleanup();
    });

    it('renders available status actions', () => {
        const actions: TicketAction[] = [
            {
                id: 'status-in_progress',
                label: 'В работе',
                kind: 'status',
                status: 'in_progress',
                tone: 'secondary',
            },
        ];

        render(
            <StatusPanel
                currentStatus={'accepted' as TicketStatus}
                actions={actions}
                onAction={vi.fn()}
                pendingActionId={null}
            />,
        );

        expect(screen.getByRole('button', { name: 'В работе' })).toBeTruthy();
    });
});
