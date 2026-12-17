import { apiRequest } from './client';
import type {
    CreateTicketPayload,
    Ticket,
    TicketDetail,
    TicketStatus,
    TicketStatusHistory,
} from './types';

const PAGE_SIZE = 200;
const MAX_PAGES = 25;

export interface TicketListParams {
    status?: TicketStatus;
    skip?: number;
    limit?: number;
}

function buildListQuery(params: TicketListParams): string {
    const query = new URLSearchParams();
    if (params.status) query.set('status', params.status);
    query.set('skip', String(params.skip ?? 0));
    query.set('limit', String(params.limit ?? 100));
    return query.toString();
}

async function fetchTicketPage(params: TicketListParams, signal?: AbortSignal): Promise<Ticket[]> {
    return apiRequest<Ticket[]>(`/tickets?${buildListQuery(params)}`, { signal });
}

export const ticketsApi = {
    list(params: TicketListParams = {}, signal?: AbortSignal): Promise<Ticket[]> {
        return fetchTicketPage(params, signal);
    },

    /** Admin overview needs the whole dataset for correct counters. */
    async listAll(signal?: AbortSignal): Promise<Ticket[]> {
        const tickets: Ticket[] = [];
        for (let page = 0; page < MAX_PAGES; page += 1) {
            const chunk = await fetchTicketPage(
                { skip: page * PAGE_SIZE, limit: PAGE_SIZE },
                signal,
            );
            tickets.push(...chunk);
            if (chunk.length < PAGE_SIZE) break;
        }
        return tickets;
    },

    get(ticketId: number, signal?: AbortSignal): Promise<TicketDetail> {
        return apiRequest<TicketDetail>(`/tickets/${ticketId}`, { signal });
    },

    create(payload: CreateTicketPayload): Promise<Ticket> {
        return apiRequest<Ticket>('/tickets', { method: 'POST', body: payload });
    },

    accept(ticketId: number): Promise<Ticket> {
        return apiRequest<Ticket>(`/tickets/${ticketId}/accept`, { method: 'POST' });
    },

    changeStatus(ticketId: number, status: TicketStatus): Promise<Ticket> {
        return apiRequest<Ticket>(`/tickets/${ticketId}/status`, {
            method: 'PATCH',
            body: { status },
        });
    },

    history(ticketId: number, signal?: AbortSignal): Promise<TicketStatusHistory[]> {
        return apiRequest<TicketStatusHistory[]>(`/tickets/${ticketId}/history?skip=0&limit=200`, {
            signal,
        });
    },
};
