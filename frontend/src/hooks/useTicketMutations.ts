import { useMutation, useQueryClient } from '@tanstack/react-query';
import { messagesApi } from '../api/messages';
import { ticketsApi } from '../api/tickets';
import { queryKeys } from '../api/queryKeys';
import { ApiError } from '../api/client';
import type { Message, Ticket, TicketDetail } from '../api/types';
import { mergeMessage } from '../domain/messages';
import type { TicketAction } from '../domain/ticket';

function invalidateTicketLists(queryClient: ReturnType<typeof useQueryClient>): void {
    void queryClient.invalidateQueries({ queryKey: queryKeys.tickets });
    void queryClient.invalidateQueries({ queryKey: queryKeys.adminTickets });
}

export function useTicketActionMutation(ticketId: number) {
    const queryClient = useQueryClient();

    return useMutation<Ticket, ApiError, TicketAction>({
        mutationFn: (action) => {
            if (action.kind === 'accept') return ticketsApi.accept(ticketId);
            if (action.status) return ticketsApi.changeStatus(ticketId, action.status);
            throw new ApiError(0, 'Некорректное действие с обращением.');
        },
        onSuccess: (ticket) => {
            queryClient.setQueryData<TicketDetail>(queryKeys.ticket(ticketId), (previous) =>
                previous ? { ...previous, ...ticket } : previous,
            );
            void queryClient.invalidateQueries({
                queryKey: queryKeys.ticketHistory(ticketId),
            });
            invalidateTicketLists(queryClient);
        },
    });
}

export function useAcceptTicketMutation() {
    const queryClient = useQueryClient();
    return useMutation<Ticket, ApiError, number>({
        mutationFn: (ticketId) => ticketsApi.accept(ticketId),
        onSuccess: (_ticket, ticketId) => {
            invalidateTicketLists(queryClient);
            void queryClient.invalidateQueries({ queryKey: queryKeys.ticket(ticketId) });
        },
    });
}

export function useSendMessageMutation(ticketId: number) {
    const queryClient = useQueryClient();

    return useMutation<Message, ApiError, string>({
        mutationFn: (content) => messagesApi.send(ticketId, content),
        onSuccess: (message) => {
            queryClient.setQueryData<Message[]>(queryKeys.messages(ticketId), (previous) =>
                mergeMessage(previous, message),
            );
        },
    });
}

export function useCreateTicketMutation() {
    const queryClient = useQueryClient();
    const mutation = useMutation<Ticket, ApiError, { subject: string; description: string }>({
        mutationFn: (payload) => ticketsApi.create(payload),
        onSuccess: () => invalidateTicketLists(queryClient),
    });
    return mutation;
}
