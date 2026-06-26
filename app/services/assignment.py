from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Ticket, TicketCategory, TicketStatus, User, UserRole

OPEN_STATUSES = [
    TicketStatus.NEW,
    TicketStatus.ASSIGNED,
    TicketStatus.IN_PROGRESS,
    TicketStatus.WAITING_USER,
    TicketStatus.WAITING_PROVIDER
]


def choose_assignee(db: Session, category: TicketCategory) -> User | None:
    query = select(User).where(User.role == UserRole.TECHNICIAN, User.active.is_(True))

    if category.default_specialty:
        specialized = db.scalars(query.where(User.specialty == category.default_specialty)).all()
        if specialized:
            return _least_loaded(db, specialized)

    technicians = db.scalars(query).all()
    if not technicians:
        return None

    return _least_loaded(db, technicians)


def _least_loaded(db: Session, technicians: list[User]) -> User:
    counts = dict(
        db.execute(
            select(Ticket.assignee_id, func.count(Ticket.id))
            .where(Ticket.status.in_(OPEN_STATUSES), Ticket.assignee_id.in_([user.id for user in technicians]))
            .group_by(Ticket.assignee_id)
        ).all()
    )

    return sorted(technicians, key=lambda user: (counts.get(user.id, 0), user.id))[0]
