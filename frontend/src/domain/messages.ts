import type { Message } from '../api/types';

/** Insert a realtime message into the cache without duplicates. */
export function mergeMessage(
    messages: readonly Message[] | undefined,
    incoming: Message,
): Message[] {
    const byId = new Map<number, Message>();
    for (const message of messages ?? []) {
        byId.set(message.id, message);
    }
    byId.set(incoming.id, { ...byId.get(incoming.id), ...incoming });
    return sortMessages([...byId.values()]);
}

export function sortMessages(messages: readonly Message[]): Message[] {
    return [...messages].sort((a, b) => {
        const byTime = a.created_at.localeCompare(b.created_at);
        return byTime !== 0 ? byTime : a.id - b.id;
    });
}

/** Minimal runtime check for untrusted WebSocket payloads. */
export function isMessage(value: unknown): value is Message {
    if (typeof value !== 'object' || value === null) return false;
    const candidate = value as Record<string, unknown>;
    return (
        typeof candidate.id === 'number' &&
        typeof candidate.ticket_id === 'number' &&
        typeof candidate.sender_id === 'number' &&
        typeof candidate.content === 'string' &&
        typeof candidate.created_at === 'string'
    );
}
