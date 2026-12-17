from repositories.base_repository import BaseRepository
from repositories.analysis_repository import AnalysisRepository
from repositories.analysis_criterion_repository import AnalysisCriterionRepository
from repositories.message_repository import MessageRepository
from repositories.ticket_repository import TicketRepository
from repositories.ticket_status_history_repository import TicketStatusHistoryRepository
from repositories.user_repository import UserRepository

from database import (
    Analysis,
    AnalysisCriterion,
    Message,
    Ticket,
    TicketStatusHistory,
    User,
)

analysis_repository: AnalysisRepository = AnalysisRepository(Analysis)

analysis_criterion_repository: AnalysisCriterionRepository = (
    AnalysisCriterionRepository(AnalysisCriterion)
)

message_repository: MessageRepository = MessageRepository(Message)

ticket_repository: TicketRepository = TicketRepository(Ticket)

ticket_status_history_repository: TicketStatusHistoryRepository = (
    TicketStatusHistoryRepository(TicketStatusHistory)
)

user_repository: UserRepository = UserRepository(User)

__all__ = [
    "AnalysisRepository",
    "AnalysisCriterionRepository",
    "MessageRepository",
    "TicketRepository",
    "TicketStatusHistoryRepository",
    "UserRepository",
    "analysis_repository",
    "analysis_criterion_repository",
    "message_repository",
    "ticket_repository",
    "ticket_status_history_repository",
    "user_repository",
]
