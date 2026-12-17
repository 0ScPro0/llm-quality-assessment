import { useQuery } from '@tanstack/react-query';
import { ticketsApi } from '../api/tickets';
import { queryKeys } from '../api/queryKeys';

export function useTicket(ticketId: number) {
    return useQuery({
        queryKey: queryKeys.ticket(ticketId),
        queryFn: ({ signal }) => ticketsApi.get(ticketId, signal),
        enabled: Number.isInteger(ticketId) && ticketId > 0,
        staleTime: 5_000,
        // Ticket status can change in another session; there is no ticket WS channel yet.
        refetchInterval: 15_000,
    });
}

export function useTicketHistory(ticketId: number) {
    return useQuery({
        queryKey: queryKeys.ticketHistory(ticketId),
        queryFn: ({ signal }) => ticketsApi.history(ticketId, signal),
        enabled: Number.isInteger(ticketId) && ticketId > 0,
        staleTime: 15_000,
    });
}
