import { Link, useParams } from 'react-router-dom';
import { useAuth } from '../auth/AuthProvider';
import { ChatPanel } from '../components/chat/ChatPanel';
import { Icon } from '../components/ui/Icon';
import { InlineError } from '../components/ui/InlineError';
import { StatusBadge } from '../components/ui/StatusBadge';
import { StatusPanel } from '../components/tickets/StatusPanel';
import { StatusTimeline } from '../components/tickets/StatusTimeline';
import { formatDateTime } from '../domain/format';
import { canSendMessage, getTicketActions, needsOperatorAssignment } from '../domain/ticket';
import { useTicketHistory, useTicket } from '../hooks/useTicketData';
import { useMessages } from '../hooks/useMessages';
import { useSendMessageMutation, useTicketActionMutation } from '../hooks/useTicketMutations';
import { useTicketWebSocket } from '../hooks/useTicketWebSocket';
import { optionalErrorMessage, toErrorMessage } from '../utils/errors';

interface TicketDetailPageProps {
    audience?: 'participant' | 'admin';
    basePath?: string;
}

export function TicketDetailPage({
    audience = 'participant',
    basePath = '/tickets',
}: TicketDetailPageProps) {
    const { user } = useAuth();
    const { ticketId: rawId } = useParams();
    const ticketId = Number(rawId);
    const isValidId = Number.isInteger(ticketId) && ticketId > 0;

    const ticketQuery = useTicket(ticketId);
    const messagesQuery = useMessages(ticketId);
    const historyQuery = useTicketHistory(ticketId);
    const socketState = useTicketWebSocket(ticketId, ticketQuery.isSuccess);
    const actionMutation = useTicketActionMutation(ticketId);
    const sendMutation = useSendMessageMutation(ticketId);

    if (!user || !isValidId) {
        return (
            <div className="card notice-card">
                <h2>Некорректный номер обращения</h2>
                <Link className="text-link" to={basePath}>
                    Вернуться к списку
                </Link>
            </div>
        );
    }

    if (ticketQuery.isPending) {
        return (
            <div className="card loading-card" role="status">
                Загрузка обращения…
            </div>
        );
    }

    if (ticketQuery.isError || !ticketQuery.data) {
        return (
            <div className="card notice-card">
                <h2>Обращение недоступно</h2>
                <InlineError message={toErrorMessage(ticketQuery.error, 'Обращение не найдено.')} />
                <Link className="text-link" to={basePath}>
                    <Icon name="arrow-left" size={16} /> Вернуться к списку
                </Link>
            </div>
        );
    }

    const ticket = ticketQuery.data;
    const actions = getTicketActions(ticket, user);
    const canSend = audience === 'participant' && canSendMessage(ticket, user);

    const disabledReason = (() => {
        if (audience === 'admin') return 'Администратор не участвует в переписке.';
        if (ticket.status === 'closed') {
            return 'Обращение закрыто. Отправка сообщений недоступна.';
        }
        if (user.role === 'operator' && ticket.operator_id !== user.id) {
            return 'Примите обращение, чтобы отвечать клиенту.';
        }
        return 'Отправка сообщений недоступна для вашей роли.';
    })();

    return (
        <div className="page ticket-detail">
            <div className="ticket-detail__top">
                <Link className="back-link" to={basePath}>
                    <Icon name="arrow-left" size={16} /> К списку обращений
                </Link>
                <div className="ticket-detail__heading">
                    <div>
                        <h1>
                            <span className="ticket-detail__number">#{ticket.id}</span>{' '}
                            {ticket.subject}
                        </h1>
                        <div className="ticket-detail__badges">
                            <StatusBadge status={ticket.status} />
                            <span className="muted">
                                Создано {formatDateTime(ticket.created_at)}
                                {ticket.closed_at &&
                                    ` · Закрыто ${formatDateTime(ticket.closed_at)}`}
                            </span>
                        </div>
                    </div>
                </div>
            </div>

            <div className="ticket-detail__grid">
                <div className="ticket-detail__primary">
                    <ChatPanel
                        ticket={ticket}
                        messages={messagesQuery.data ?? []}
                        currentUserId={user.id}
                        socketState={socketState}
                        canSend={canSend}
                        disabledReason={disabledReason}
                        sending={sendMutation.isPending}
                        error={optionalErrorMessage(sendMutation.error)}
                        onSend={async (content) => {
                            sendMutation.reset();
                            await sendMutation.mutateAsync(content);
                        }}
                    />
                    {messagesQuery.isError && (
                        <InlineError
                            message={toErrorMessage(
                                messagesQuery.error,
                                'Не удалось загрузить сообщения.',
                            )}
                        />
                    )}
                </div>

                <aside className="ticket-detail__aside">
                    <StatusPanel
                        currentStatus={ticket.status}
                        actions={actions}
                        onAction={(action) => {
                            actionMutation.reset();
                            void actionMutation.mutateAsync(action).catch(() => undefined);
                        }}
                        pendingActionId={
                            actionMutation.isPending ? actionMutation.variables?.id : undefined
                        }
                        error={optionalErrorMessage(actionMutation.error)}
                        notice={
                            needsOperatorAssignment(ticket) && audience === 'admin'
                                ? 'Оператор не назначен. Назначение выполняется оператором через принятие заявки.'
                                : null
                        }
                    />

                    <section className="card detail-card" aria-labelledby="detail-title">
                        <div className="card__header">
                            <h2 id="detail-title">Информация</h2>
                        </div>
                        <div className="card__body">
                            <dl className="detail-list">
                                <div>
                                    <dt>Клиент</dt>
                                    <dd>#{ticket.client_id}</dd>
                                </div>
                                <div>
                                    <dt>Оператор</dt>
                                    <dd>
                                        {ticket.operator_id === null
                                            ? 'Не назначен'
                                            : `#${ticket.operator_id}`}
                                    </dd>
                                </div>
                                <div>
                                    <dt>Создано</dt>
                                    <dd>{formatDateTime(ticket.created_at)}</dd>
                                </div>
                                <div>
                                    <dt>Закрыто</dt>
                                    <dd>{formatDateTime(ticket.closed_at)}</dd>
                                </div>
                            </dl>
                            {ticket.description && (
                                <div className="description-box">
                                    <h3>Первоначальное описание</h3>
                                    <p>{ticket.description}</p>
                                </div>
                            )}
                        </div>
                    </section>

                    <section className="card detail-card" aria-labelledby="history-title">
                        <div className="card__header">
                            <h2 id="history-title">История статусов</h2>
                        </div>
                        <div className="card__body">
                            {historyQuery.isPending && <p className="muted">Загрузка…</p>}
                            {historyQuery.isError && (
                                <InlineError message={toErrorMessage(historyQuery.error)} />
                            )}
                            {historyQuery.data && <StatusTimeline history={historyQuery.data} />}
                        </div>
                    </section>
                </aside>
            </div>
        </div>
    );
}
