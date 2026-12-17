import { useEffect, useState, type FormEvent } from 'react';
import type { Ticket } from '../../api/types';
import { useCreateTicketMutation } from '../../hooks/useTicketMutations';
import { Button } from '../ui/Button';
import { TextAreaField, TextField } from '../ui/Fields';
import { InlineError } from '../ui/InlineError';
import { Modal } from '../ui/Modal';
import { toErrorMessage } from '../../utils/errors';

const SUBJECT_MAX = 255;
const DESCRIPTION_MAX = 10_000;

interface CreateTicketDialogProps {
    open: boolean;
    onClose: () => void;
    onCreated: (ticket: Ticket) => void;
}

export function CreateTicketDialog({ open, onClose, onCreated }: CreateTicketDialogProps) {
    const mutation = useCreateTicketMutation();
    const [subject, setSubject] = useState('');
    const [description, setDescription] = useState('');
    const [validationError, setValidationError] = useState<string | null>(null);

    useEffect(() => {
        if (!open) return;
        setSubject('');
        setDescription('');
        setValidationError(null);
        mutation.reset();
    }, [open]);

    const handleSubmit = async (event: FormEvent<HTMLFormElement>): Promise<void> => {
        event.preventDefault();
        if (!subject.trim() || !description.trim()) {
            setValidationError('Укажите тему и описание проблемы.');
            return;
        }
        setValidationError(null);
        try {
            const ticket = await mutation.mutateAsync({
                subject: subject.trim(),
                description: description.trim(),
            });
            onCreated(ticket);
        } catch {
            // The mutation error is rendered from `mutation.error`.
        }
    };

    return (
        <Modal
            open={open}
            onClose={onClose}
            title="Новое обращение"
            description="Опишите проблему — оператор увидит её в очереди и сможет принять заявку."
            footer={
                <>
                    <Button variant="secondary" onClick={onClose}>
                        Отмена
                    </Button>
                    <Button type="submit" form="create-ticket-form" loading={mutation.isPending}>
                        Создать обращение
                    </Button>
                </>
            }
        >
            <form
                id="create-ticket-form"
                className="stack-form"
                onSubmit={(event) => void handleSubmit(event)}
            >
                <TextField
                    label="Тема"
                    required
                    maxLength={SUBJECT_MAX}
                    value={subject}
                    onChange={(event) => setSubject(event.target.value)}
                    placeholder="Например: не работает вход в аккаунт"
                    hint={`${subject.length}/${SUBJECT_MAX}`}
                />
                <TextAreaField
                    label="Описание проблемы"
                    required
                    rows={6}
                    maxLength={DESCRIPTION_MAX}
                    value={description}
                    onChange={(event) => setDescription(event.target.value)}
                    placeholder="Расскажите подробнее, что произошло и что вы уже пробовали."
                    hint={`${description.length}/${DESCRIPTION_MAX}`}
                />
                <InlineError
                    message={
                        validationError ?? (mutation.error ? toErrorMessage(mutation.error) : null)
                    }
                />
            </form>
        </Modal>
    );
}
