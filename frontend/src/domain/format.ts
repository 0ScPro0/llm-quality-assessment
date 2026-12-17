const dateTimeFormatter = new Intl.DateTimeFormat('ru-RU', {
    dateStyle: 'medium',
    timeStyle: 'short',
});
const dateFormatter = new Intl.DateTimeFormat('ru-RU', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
});
const timeFormatter = new Intl.DateTimeFormat('ru-RU', {
    hour: '2-digit',
    minute: '2-digit',
});
const dayFormatter = new Intl.DateTimeFormat('ru-RU', {
    day: 'numeric',
    month: 'long',
});

function parseDate(value: string | null | undefined): Date | null {
    if (!value) return null;
    const date = new Date(value);
    return Number.isNaN(date.getTime()) ? null : date;
}

export function formatDateTime(value: string | null | undefined): string {
    const date = parseDate(value);
    return date ? dateTimeFormatter.format(date) : '—';
}

export function formatDate(value: string | null | undefined): string {
    const date = parseDate(value);
    return date ? dateFormatter.format(date) : '—';
}

export function formatTime(value: string | null | undefined): string {
    const date = parseDate(value);
    return date ? timeFormatter.format(date) : '';
}

export function formatDayLabel(value: string): string {
    const date = parseDate(value);
    return date ? dayFormatter.format(date) : '';
}

export function dayKey(value: string): string {
    return value.slice(0, 10);
}
