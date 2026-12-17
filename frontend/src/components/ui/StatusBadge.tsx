import type { TicketStatus } from '../../api/types';
import { STATUS_LABELS } from '../../domain/ticket';

const TONES: Record<TicketStatus, string> = {
    new: 'info',
    accepted: 'info',
    in_progress: 'accent',
    waiting_client: 'warning',
    resolved: 'success',
    closed: 'neutral',
    reopened: 'danger',
};

export function StatusBadge({ status }: { status: TicketStatus }) {
    return (
        <span className={`status-badge status-badge--${TONES[status]}`}>
            {STATUS_LABELS[status]}
        </span>
    );
}
