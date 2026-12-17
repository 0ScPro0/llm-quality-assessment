import { useEffect, useRef, useState, type FormEvent, type KeyboardEvent } from 'react';
import type { Message, TicketDetail } from '../../api/types';
import { dayKey, formatDayLabel, formatTime } from '../../domain/format';
import type { SocketState } from '../../hooks/useTicketWebSocket';
import { Button } from '../ui/Button';
import { InlineError } from '../ui/InlineError';
import { Icon } from '../ui/Icon';

const MAX_MESSAGE_LENGTH = 10_000;

interface ChatPanelProps {
    ticket: TicketDetail;
    messages: readonly Message[];
    currentUserId: number;
    socketState: SocketState;
    canSend: boolean;
    disabledReason: string | null;
    sending: boolean;
    error: string | null;
    onSend: (content: string) => Promise<void>;
}

const SOCKET_LABELS: Record<SocketState, string> = {
    connecting: 'Подключение…',
    connected: 'Онлайн',
    reconnecting: 'Переподключение…',
    offline: 'Не подключено',
};

export function ChatPanel({
    ticket,
    messages,
    currentUserId,
    socketState,
    canSend,
    disabledReason,
    sending,
    error,
    onSend,
}: ChatPanelProps) {
    const [draft, setDraft] = useState('');
    const listRef = useRef<HTMLDivElement>(null);
    const formRef = useRef<HTMLFormElement>(null);

    useEffect(() => {
        const list = listRef.current;
        if (list) list.scrollTop = list.scrollHeight;
    }, [messages.length, ticket.id]);

    const senderLabel = (senderId: number): string => {
        if (senderId === currentUserId) return 'Вы';
        if (senderId === ticket.operator_id) return 'Оператор';
        if (senderId === ticket.client_id) return 'Клиент';
        return `Участник #${senderId}`;
    };

    const sendMessage = async (event: FormEvent<HTMLFormElement>): Promise<void> => {
        event.preventDefault();
        const content = draft.trim();
        if (!content || content.length > MAX_MESSAGE_LENGTH) return;
        try {
            await onSend(content);
            setDraft('');
        } catch {
            // Error is displayed by the parent component.
        }
    };

    const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>): void => {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            formRef.current?.requestSubmit();
        }
    };

    let previousDay = '';

    return (
        <section className="card chat-card" aria-labelledby="chat-title">
            <div className="card__header chat-card__header">
                <div>
                    <h2 id="chat-title">Переписка</h2>
                    <p>История обращения доступна даже после закрытия.</p>
                </div>
                <span className={`socket-status socket-status--${socketState}`} role="status">
                    <span className="socket-status__dot" aria-hidden="true" />
                    {SOCKET_LABELS[socketState]}
                </span>
            </div>

            <div className="chat-card__messages" ref={listRef} aria-live="polite">
                {messages.length === 0 && (
                    <p className="muted chat-card__empty">Сообщений пока нет.</p>
                )}
                {messages.map((message) => {
                    const currentDay = dayKey(message.created_at);
                    const showDay = currentDay !== previousDay;
                    previousDay = currentDay;
                    const mine = message.sender_id === currentUserId;

                    return (
                        <div key={message.id}>
                            {showDay && (
                                <div className="chat-day-divider">
                                    <span>{formatDayLabel(message.created_at)}</span>
                                </div>
                            )}
                            <div
                                className={`message ${mine ? 'message--mine' : 'message--theirs'}`}
                            >
                                <div className="message__meta">
                                    <strong>{senderLabel(message.sender_id)}</strong>
                                    <time dateTime={message.created_at}>
                                        {formatTime(message.created_at)}
                                    </time>
                                </div>
                                <div className="message__bubble">{message.content}</div>
                            </div>
                        </div>
                    );
                })}
            </div>

            <form
                ref={formRef}
                className="chat-composer"
                onSubmit={(event) => void sendMessage(event)}
            >
                {canSend ? (
                    <>
                        <textarea
                            className="chat-composer__input"
                            rows={2}
                            maxLength={MAX_MESSAGE_LENGTH}
                            value={draft}
                            onChange={(event) => setDraft(event.target.value)}
                            onKeyDown={handleKeyDown}
                            placeholder="Напишите сообщение… (Enter — отправить, Shift+Enter — новая строка)"
                            aria-label="Текст сообщения"
                        />
                        <div className="chat-composer__footer">
                            <span className="chat-composer__counter">
                                {draft.trim().length}/{MAX_MESSAGE_LENGTH}
                            </span>
                            <Button
                                type="submit"
                                loading={sending}
                                disabled={draft.trim().length === 0}
                                icon={<Icon name="send" size={16} />}
                            >
                                Отправить
                            </Button>
                        </div>
                    </>
                ) : (
                    <div className="chat-composer__locked" role="status">
                        <Icon name="alert" size={18} />
                        <span>{disabledReason ?? 'Отправка сообщений недоступна.'}</span>
                    </div>
                )}
                <InlineError message={error} />
            </form>
        </section>
    );
}
