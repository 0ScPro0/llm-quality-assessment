import { Link } from 'react-router-dom';

export function NotFoundPage() {
    return (
        <div className="card notice-card">
            <h1>Страница не найдена</h1>
            <p>Проверьте адрес или вернитесь к списку обращений.</p>
            <Link className="text-link" to="/">
                На главную
            </Link>
        </div>
    );
}
