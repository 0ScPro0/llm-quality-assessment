import { apiRequest } from './client';
import type { Message } from './types';

const PAGE_SIZE = 200;
const MAX_PAGES = 10;

export const messagesApi = {
    async list(ticketId: number, signal?: AbortSignal): Promise<Message[]> {
        const messages: Message[] = [];
        for (let page = 0; page < MAX_PAGES; page += 1) {
            const chunk = await apiRequest<Message[]>(
                `/tickets/${ticketId}/messages?skip=${page * PAGE_SIZE}&limit=${PAGE_SIZE}`,
                { signal },
            );
            messages.push(...chunk);
            if (chunk.length < PAGE_SIZE) break;
        }
        return messages;
    },

    send(ticketId: number, content: string): Promise<Message> {
        return apiRequest<Message>(`/tickets/${ticketId}/messages`, {
            method: 'POST',
            body: { content },
        });
    },
};
