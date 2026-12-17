import type { TicketStatusHistory } from '../../api/types';
import { formatDateTime } from '../../domain/format';
import { STATUS_LABELS } from '../../domain/ticket';

export function StatusTimeline({ history }: { history: readonly TicketStatusHistory[] }) {
    if (history.length === 0) {
        return <p className="muted">История изменений пока пуста.</p>;
    }

    return (
        <ol className="timeline">
            {history.map((item) => (
                <li className="timeline__item" key={item.id}>
                    <span className="timeline__dot" aria-hidden="true" />
                    <div>
                        <strong>
                            {item.old_status
                                ? `${STATUS_LABELS[item.old_status]} → ${STATUS_LABELS[item.new_status]}`
                                : `Обращение создано · ${STATUS_LABELS[item.new_status]}`}
                        </strong>
                        <span className="timeline__date">{formatDateTime(item.created_at)}</span>
                    </div>
                </li>
            ))}
        </ol>
    );
}
