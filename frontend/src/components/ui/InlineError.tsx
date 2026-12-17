export function InlineError({ message }: { message: string | null | undefined }) {
    if (!message) return null;
    return (
        <div className="inline-error" role="alert">
            {message}
        </div>
    );
}
