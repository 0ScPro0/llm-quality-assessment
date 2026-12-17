import { useQuery } from '@tanstack/react-query';
import { ticketsApi, type TicketListParams } from '../api/tickets';
import { queryKeys } from '../api/queryKeys';

export function useTickets(params: TicketListParams = {}) {
    return useQuery({
        queryKey: [...queryKeys.tickets, params] as const,
        queryFn: ({ signal }) => ticketsApi.list(params, signal),
        staleTime: 10_000,
        refetchInterval: 30_000,
    });
}

export function useAdminTickets() {
    return useQuery({
        queryKey: queryKeys.adminTickets,
        queryFn: ({ signal }) => ticketsApi.listAll(signal),
        staleTime: 10_000,
        refetchInterval: 30_000,
    });
}
