export type UserRole = 'client' | 'operator' | 'admin';

export interface User {
    id: number;
    name: string;
    email: string;
    role: UserRole;
    created_at: string;
}

export interface TokenPair {
    access_token: string;
    token_type: string;
    access_token_expires_in: number;
    refresh_token: string;
    refresh_token_expires_in: number;
}

export interface AuthResponse {
    user: User;
    token: TokenPair;
}

export type TicketStatus =
    'new' | 'accepted' | 'in_progress' | 'waiting_client' | 'resolved' | 'closed' | 'reopened';

export interface Ticket {
    id: number;
    client_id: number;
    operator_id: number | null;
    subject: string;
    status: TicketStatus;
    created_at: string;
    closed_at: string | null;
}

export interface TicketDetail extends Ticket {
    description: string | null;
}

export interface Message {
    id: number;
    ticket_id: number;
    sender_id: number;
    content: string;
    created_at: string;
}

export interface TicketStatusHistory {
    id: number;
    ticket_id: number;
    old_status: TicketStatus | null;
    new_status: TicketStatus;
    changed_by: number | null;
    created_at: string;
}

export interface CreateTicketPayload {
    subject: string;
    description: string;
}
