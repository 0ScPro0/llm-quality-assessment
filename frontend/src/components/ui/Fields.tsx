import { useId, type InputHTMLAttributes, type TextareaHTMLAttributes } from 'react';

interface BaseFieldProps {
    label: string;
    error?: string | null;
    hint?: string;
}

type TextFieldProps = BaseFieldProps & InputHTMLAttributes<HTMLInputElement>;
type TextAreaFieldProps = BaseFieldProps & TextareaHTMLAttributes<HTMLTextAreaElement>;

export function TextField({ label, error, hint, id, ...rest }: TextFieldProps) {
    const generatedId = useId();
    const fieldId = id ?? generatedId;
    const errorId = `${fieldId}-error`;
    const hintId = `${fieldId}-hint`;

    return (
        <div className={`field ${error ? 'field--invalid' : ''}`}>
            <label className="field__label" htmlFor={fieldId}>
                {label}
            </label>
            <input
                {...rest}
                id={fieldId}
                className="field__control"
                aria-invalid={error ? true : undefined}
                aria-describedby={error ? errorId : hint ? hintId : undefined}
            />
            {hint && !error && (
                <span className="field__hint" id={hintId}>
                    {hint}
                </span>
            )}
            {error && (
                <span className="field__error" id={errorId} role="alert">
                    {error}
                </span>
            )}
        </div>
    );
}

export function TextAreaField({ label, error, hint, id, ...rest }: TextAreaFieldProps) {
    const generatedId = useId();
    const fieldId = id ?? generatedId;
    const errorId = `${fieldId}-error`;
    const hintId = `${fieldId}-hint`;

    return (
        <div className={`field ${error ? 'field--invalid' : ''}`}>
            <label className="field__label" htmlFor={fieldId}>
                {label}
            </label>
            <textarea
                {...rest}
                id={fieldId}
                className="field__control field__control--textarea"
                aria-invalid={error ? true : undefined}
                aria-describedby={error ? errorId : hint ? hintId : undefined}
            />
            {hint && !error && (
                <span className="field__hint" id={hintId}>
                    {hint}
                </span>
            )}
            {error && (
                <span className="field__error" id={errorId} role="alert">
                    {error}
                </span>
            )}
        </div>
    );
}
