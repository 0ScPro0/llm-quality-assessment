interface SpinnerProps {
    size?: 'small' | 'normal' | 'large';
}

export function Spinner({ size = 'normal' }: SpinnerProps) {
    return <span className={`spinner spinner--${size}`} aria-hidden="true" />;
}
