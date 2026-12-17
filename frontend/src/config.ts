const trimTrailingSlashes = (value: string): string => value.replace(/\/+$/, '');

/**
 * Runtime configuration. Values are injected at build time by Vite; see .env.example.
 */
export const config = {
    apiBaseUrl: trimTrailingSlashes(
        import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000/api',
    ),
    wsBaseUrl: trimTrailingSlashes(import.meta.env.VITE_WS_BASE_URL ?? 'ws://localhost:8000'),
} as const;
