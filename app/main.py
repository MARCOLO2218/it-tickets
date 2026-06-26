from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.core.database import Base, SessionLocal, engine, get_db
from app.models import Ticket, TicketStatus, User, UserRole
from app.seed import seed_initial_data


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_initial_data(db)
    yield


app = FastAPI(title="Tickets IT", version="0.1.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    tickets = db.query(Ticket).order_by(Ticket.created_at.desc()).limit(20).all()
    users = db.query(User).filter(User.role == UserRole.TECHNICIAN, User.active.is_(True)).all()
    open_statuses = {
        TicketStatus.NEW,
        TicketStatus.ASSIGNED,
        TicketStatus.IN_PROGRESS,
        TicketStatus.WAITING_USER,
        TicketStatus.WAITING_PROVIDER
    }

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "tickets": tickets,
            "users": users,
            "open_count": sum(1 for ticket in tickets if ticket.status in open_statuses),
            "progress_count": sum(1 for ticket in tickets if ticket.status == TicketStatus.IN_PROGRESS),
            "waiting_count": sum(
                1 for ticket in tickets if ticket.status in {TicketStatus.WAITING_USER, TicketStatus.WAITING_PROVIDER}
            )
        }
    )


@app.get("/health")
def health():
    return {"status": "ok"}
