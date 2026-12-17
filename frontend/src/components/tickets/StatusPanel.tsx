import type { TicketStatus } from '../../api/types';
import { STATUS_LABELS, type TicketAction } from '../../domain/ticket';
import { Button } from '../ui/Button';
import { InlineError } from '../ui/InlineError';

interface StatusPanelProps {
    currentStatus: TicketStatus;
    actions: readonly TicketAction[];
    onAction: (action: TicketAction) => void;
    pendingActionId?: string | null;
    error?: string | null;
    notice?: string | null;
}

export function StatusPanel({
    currentStatus,
    actions,
    onAction,
    pendingActionId,
    error,
    notice,
}: StatusPanelProps) {
    return (
        <section className="card status-panel" aria-labelledby="status-panel-title">
            <div className="card__header">
                <div>
                    <h2 id="status-panel-title">Статус обращения</h2>
                    <p>Текущий статус: {STATUS_LABELS[currentStatus]}</p>
                </div>
            </div>
            <div className="card__body">
                {notice && <p className="notice-line">{notice}</p>}
                {actions.length > 0 ? (
                    <div className="status-actions">
                        {actions.map((action) => (
                            <Button
                                key={action.id}
                                variant={action.tone}
                                loading={pendingActionId === action.id}
                                onClick={() => onAction(action)}
                            >
                                {action.label}
                            </Button>
                        ))}
                    </div>
                ) : (
                    <p className="muted">Доступных действий для вашей роли нет.</p>
                )}
                <InlineError message={error} />
            </div>
        </section>
    );
}
