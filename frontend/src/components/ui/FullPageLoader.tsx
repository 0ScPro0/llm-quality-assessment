import { Spinner } from './Spinner';

export function FullPageLoader({ label = 'Загрузка…' }: { label?: string }) {
    return (
        <div className="full-page-loader" role="status">
            <Spinner size="large" />
            <span>{label}</span>
        </div>
    );
}
