import { describe, expect, it } from 'vitest';
import type { Message } from '../api/types';
import { isMessage, mergeMessage } from './messages';

const base: Message = {
    id: 1,
    ticket_id: 5,
    sender_id: 9,
    content: 'Привет',
    created_at: '2026-01-01T10:00:00Z',
};

describe('chat message helpers', () => {
    it('merges by id and keeps chronological order', () => {
        const merged = mergeMessage(
            [{ ...base, id: 3, created_at: '2026-01-01T10:02:00Z' }, base],
            { ...base, id: 2, created_at: '2026-01-01T10:01:00Z' },
        );

        expect(merged.map((message) => message.id)).toEqual([1, 2, 3]);
    });

    it('replaces an existing message with the newer payload', () => {
        const merged = mergeMessage([base], { ...base, content: 'Привет!' });
        expect(merged).toHaveLength(1);
        expect(merged[0].content).toBe('Привет!');
    });

    it('rejects malformed realtime payloads', () => {
        expect(isMessage(base)).toBe(true);
        expect(isMessage({ ...base, content: 42 })).toBe(false);
        expect(isMessage(null)).toBe(false);
    });
});
