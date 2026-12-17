const ACCESS_TOKEN_KEY = 'llmqa.accessToken';

/**
 * The backend uses bearer tokens, so the token has to be readable by JS.
 * sessionStorage limits exposure to the current browser tab; never persist
 * passwords or personal data here.
 */
export function getAccessToken(): string | null {
    try {
        return sessionStorage.getItem(ACCESS_TOKEN_KEY);
    } catch {
        return null;
    }
}

export function saveAccessToken(token: string): void {
    if (!token) return;
    try {
        sessionStorage.setItem(ACCESS_TOKEN_KEY, token);
    } catch {
        // Storage can be unavailable (private mode / disabled storage).
        // The app keeps working in-memory until reload.
    }
}

export function clearAccessToken(): void {
    try {
        sessionStorage.removeItem(ACCESS_TOKEN_KEY);
    } catch {
        // Ignore storage failures.
    }
}
