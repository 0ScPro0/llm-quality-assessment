import { useQuery } from '@tanstack/react-query';
import { messagesApi } from '../api/messages';
import { queryKeys } from '../api/queryKeys';

export function useMessages(ticketId: number) {
    return useQuery({
        queryKey: queryKeys.messages(ticketId),
        queryFn: ({ signal }) => messagesApi.list(ticketId, signal),
        enabled: Number.isInteger(ticketId) && ticketId > 0,
        staleTime: 30_000,
        refetchOnWindowFocus: false,
    });
}
