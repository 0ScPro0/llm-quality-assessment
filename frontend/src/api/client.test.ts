import { afterEach, describe, expect, it, vi } from 'vitest';
import { apiRequest, ApiError, setUnauthorizedHandler } from './client';

const fetchMock = vi.fn();

afterEach(() => {
    vi.unstubAllGlobals();
    setUnauthorizedHandler(null);
    fetchMock.mockReset();
});

describe('apiRequest', () => {
    it('adds JSON headers and returns parsed data', async () => {
        fetchMock.mockResolvedValue(new Response(JSON.stringify({ id: 1 }), { status: 200 }));
        vi.stubGlobal('fetch', fetchMock);

        const result = await apiRequest<{ id: number }>('/tickets', {
            method: 'POST',
            body: { subject: 'Тест' },
        });

        expect(result).toEqual({ id: 1 });
        const [, init] = fetchMock.mock.calls[0];
        expect(init.method).toBe('POST');
        expect(init.body).toBe(JSON.stringify({ subject: 'Тест' }));
        expect(init.headers.get('Content-Type')).toBe('application/json');
    });

    it('surfaces backend error details', async () => {
        fetchMock.mockResolvedValue(
            new Response(JSON.stringify({ detail: 'Нет доступа' }), { status: 403 }),
        );
        vi.stubGlobal('fetch', fetchMock);

        await expect(apiRequest('/tickets/1')).rejects.toMatchObject({
            status: 403,
            message: 'Нет доступа',
        });
    });

    it('formats validation errors', async () => {
        fetchMock.mockResolvedValue(
            new Response(
                JSON.stringify({
                    detail: [{ loc: ['body', 'subject'], msg: 'Field required' }],
                }),
                { status: 422 },
            ),
        );
        vi.stubGlobal('fetch', fetchMock);

        await expect(apiRequest('/tickets', { method: 'POST' })).rejects.toMatchObject({
            message: 'subject: Field required',
        });
    });

    it('notifies about expired sessions', async () => {
        fetchMock.mockResolvedValue(
            new Response(JSON.stringify({ detail: 'Invalid token' }), { status: 401 }),
        );
        vi.stubGlobal('fetch', fetchMock);
        const onUnauthorized = vi.fn();
        setUnauthorizedHandler(onUnauthorized);

        await expect(apiRequest('/auth/me')).rejects.toBeInstanceOf(ApiError);
        expect(onUnauthorized).toHaveBeenCalledOnce();
    });

    it('does not log out on failed login', async () => {
        fetchMock.mockResolvedValue(
            new Response(JSON.stringify({ detail: 'Invalid email or password' }), {
                status: 401,
            }),
        );
        vi.stubGlobal('fetch', fetchMock);
        const onUnauthorized = vi.fn();
        setUnauthorizedHandler(onUnauthorized);

        await expect(
            apiRequest('/auth/login', { method: 'POST', unauthenticated: true }),
        ).rejects.toBeInstanceOf(ApiError);
        expect(onUnauthorized).not.toHaveBeenCalled();
    });
});
