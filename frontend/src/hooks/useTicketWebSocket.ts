import { useEffect, useState } from 'react';
import { useQueryClient } from '@tanstack/react-query';
import { queryKeys } from '../api/queryKeys';
import { getAccessToken } from '../auth/tokenStorage';
import { config } from '../config';
import type { Message } from '../api/types';
import { isMessage, mergeMessage } from '../domain/messages';

export type SocketState = 'connecting' | 'connected' | 'reconnecting' | 'offline';

const MAX_RECONNECT_DELAY_MS = 30_000;

/**
 * Subscribes to `message.created` events. Messages are still sent over REST so
 * validation and authorization stay in one place on the backend.
 */
export function useTicketWebSocket(ticketId: number, enabled: boolean): SocketState {
    const queryClient = useQueryClient();
    const [state, setState] = useState<SocketState>('connecting');

    useEffect(() => {
        if (!enabled || !Number.isInteger(ticketId) || ticketId <= 0) {
            setState('offline');
            return;
        }

        const token = getAccessToken();
        if (!token) {
            setState('offline');
            return;
        }

        let disposed = false;
        let attempt = 0;
        let reconnectTimer: number | undefined;
        let socket: WebSocket | undefined;

        const key = queryKeys.messages(ticketId);

        const connect = (): void => {
            if (disposed) return;
            setState(attempt === 0 ? 'connecting' : 'reconnecting');

            const url = `${config.wsBaseUrl}/ws/tickets/${ticketId}?token=${encodeURIComponent(token)}`;
            socket = new WebSocket(url);

            socket.onopen = () => {
                if (disposed) return;
                attempt = 0;
                setState('connected');
                // Catch messages sent while the socket was down.
                void queryClient.invalidateQueries({ queryKey: key });
            };

            socket.onmessage = (event: MessageEvent<string>) => {
                if (disposed || typeof event.data !== 'string') return;
                try {
                    const envelope: unknown = JSON.parse(event.data);
                    const payload = (envelope as { data?: unknown } | null)?.data;
                    const type = (envelope as { type?: unknown } | null)?.type;
                    if (type === 'message.created' && isMessage(payload)) {
                        if (payload.ticket_id !== ticketId) return;
                        queryClient.setQueryData<Message[]>(key, (previous) =>
                            mergeMessage(previous, payload),
                        );
                    }
                } catch {
                    // Ignore malformed frames; REST history remains authoritative.
                }
            };

            socket.onerror = () => {
                socket?.close();
            };

            socket.onclose = () => {
                if (disposed) return;
                setState('reconnecting');
                attempt += 1;
                const delay = Math.min(MAX_RECONNECT_DELAY_MS, 1_000 * 2 ** Math.min(attempt, 5));
                reconnectTimer = window.setTimeout(connect, delay);
            };
        };

        connect();

        return () => {
            disposed = true;
            if (reconnectTimer !== undefined) window.clearTimeout(reconnectTimer);
            socket?.close();
        };
    }, [ticketId, enabled, queryClient]);

    return state;
}
