export const queryKeys = {
    tickets: ['tickets'] as const,
    adminTickets: ['admin-tickets'] as const,
    ticket: (ticketId: number) => ['ticket', ticketId] as const,
    ticketHistory: (ticketId: number) => ['ticket-history', ticketId] as const,
    messages: (ticketId: number) => ['messages', ticketId] as const,
} as const;
