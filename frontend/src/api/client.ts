import { clearAccessToken, getAccessToken } from '../auth/tokenStorage';
import { config } from '../config';

export class ApiError extends Error {
    readonly status: number;
    readonly payload: unknown;

    constructor(status: number, message: string, payload: unknown = null) {
        super(message);
        this.name = 'ApiError';
        this.status = status;
        this.payload = payload;
    }
}

export interface ApiRequestOptions {
    method?: 'GET' | 'POST' | 'PATCH' | 'PUT' | 'DELETE';
    body?: unknown;
    signal?: AbortSignal;
    /** Login/register must not trigger the global logout handler on 401. */
    unauthenticated?: boolean;
}

type UnauthorizedHandler = () => void;

let unauthorizedHandler: UnauthorizedHandler | null = null;

export function setUnauthorizedHandler(handler: UnauthorizedHandler | null): void {
    unauthorizedHandler = handler;
}

const DEFAULT_MESSAGES: Record<number, string> = {
    400: 'Некорректный запрос. Проверьте введённые данные.',
    401: 'Требуется авторизация.',
    403: 'Недостаточно прав для выполнения действия.',
    404: 'Запрошенный ресурс не найден.',
    409: 'Конфликт: такое действие уже выполнено.',
    500: 'Ошибка сервера. Попробуйте позже.',
};

function formatValidationIssue(item: unknown): string {
    if (typeof item !== 'object' || item === null) return 'Некорректное поле';
    const issue = item as { loc?: unknown; msg?: unknown };
    const loc = Array.isArray(issue.loc)
        ? issue.loc.filter((part) => part !== 'body').join('.')
        : '';
    const message = typeof issue.msg === 'string' ? issue.msg : 'некорректное значение';
    return loc ? `${loc}: ${message}` : message;
}

async function readError(response: Response): Promise<{ message: string; payload: unknown }> {
    try {
        const payload: unknown = await response.json();
        const detail = (payload as { detail?: unknown } | null)?.detail;

        if (typeof detail === 'string' && detail.trim()) {
            return { message: detail, payload };
        }
        if (Array.isArray(detail)) {
            return { message: detail.map(formatValidationIssue).join('; '), payload };
        }
    } catch {
        // Response body is empty or not JSON.
    }

    return {
        message: DEFAULT_MESSAGES[response.status] ?? `Ошибка сервера (${response.status}).`,
        payload: null,
    };
}

export async function apiRequest<T>(path: string, options: ApiRequestOptions = {}): Promise<T> {
    const headers = new Headers({ Accept: 'application/json' });
    if (options.body !== undefined) {
        headers.set('Content-Type', 'application/json');
    }

    const token = options.unauthenticated ? null : getAccessToken();
    if (token) {
        headers.set('Authorization', `Bearer ${token}`);
    }

    let response: Response;
    try {
        response = await fetch(`${config.apiBaseUrl}${path}`, {
            method: options.method ?? 'GET',
            headers,
            body: options.body === undefined ? undefined : JSON.stringify(options.body),
            signal: options.signal,
        });
    } catch (error) {
        if (error instanceof DOMException && error.name === 'AbortError') {
            throw error;
        }
        throw new ApiError(0, 'Не удалось связаться с сервером. Проверьте подключение.');
    }

    if (!response.ok) {
        const { message, payload } = await readError(response);
        if (response.status === 401 && !options.unauthenticated) {
            clearAccessToken();
            unauthorizedHandler?.();
        }
        throw new ApiError(response.status, message, payload);
    }

    if (response.status === 204) {
        return undefined as T;
    }

    try {
        return (await response.json()) as T;
    } catch {
        throw new ApiError(response.status, 'Сервер вернул некорректный ответ.');
    }
}
