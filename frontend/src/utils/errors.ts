import { ApiError } from '../api/client';

export function toErrorMessage(error: unknown, fallback = 'Что-то пошло не так.'): string {
    if (error instanceof ApiError) return error.message;
    return fallback;
}

/** Returns null when there is no error, so callers do not render a fallback. */
export function optionalErrorMessage(error: unknown): string | null {
    return error ? toErrorMessage(error) : null;
}
