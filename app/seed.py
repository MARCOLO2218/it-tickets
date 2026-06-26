from sqlalchemy.orm import Session

from app.models import Ticket, TicketCategory, TicketChannel, TicketPriority, TicketStatus, User, UserRole
from app.services.assignment import choose_assignee


def seed_initial_data(db: Session) -> None:
    if db.query(User).first():
        return

    users = [
        User(name="Administrador", email="admin@empresa.local", role=UserRole.ADMIN),
        User(name="Jefe IT", email="jefe@empresa.local", role=UserRole.MANAGER),
        User(name="Helpdesk", email="helpdesk@empresa.local", role=UserRole.TECHNICIAN, specialty="HELPDESK"),
        User(name="Infraestructura", email="infra@empresa.local", role=UserRole.TECHNICIAN, specialty="INFRASTRUCTURE"),
        User(name="Analista desarrollador", email="dev@empresa.local", role=UserRole.TECHNICIAN, specialty="DEVELOPMENT"),
        User(name="Desarrollador SAP B1", email="sap@empresa.local", role=UserRole.TECHNICIAN, specialty="SAP"),
        User(name="Usuario Demo", email="usuario@empresa.local", role=UserRole.REQUESTER)
    ]
    db.add_all(users)
    db.flush()

    categories = [
        TicketCategory(name="Soporte general", default_specialty="HELPDESK"),
        TicketCategory(name="Impresoras", default_specialty="HELPDESK"),
        TicketCategory(name="Redes", default_specialty="INFRASTRUCTURE"),
        TicketCategory(name="Servidores", default_specialty="INFRASTRUCTURE"),
        TicketCategory(name="Desarrollo interno", default_specialty="DEVELOPMENT"),
        TicketCategory(name="SAP Business One", default_specialty="SAP")
    ]
    db.add_all(categories)
    db.flush()

    requester = next(user for user in users if user.role == UserRole.REQUESTER)
    sample_tickets = [
        ("IT-000001", "No imprime desde contabilidad", "La impresora no responde.", "Impresoras", TicketPriority.MEDIUM),
        ("IT-000002", "Error al abrir SAP Business One", "SAP muestra error al iniciar.", "SAP Business One", TicketPriority.HIGH),
        ("IT-000003", "Lentitud en red de bodega", "La red esta intermitente.", "Redes", TicketPriority.CRITICAL),
        ("IT-000004", "Cambio en reporte de ventas", "Agregar columna de margen.", "Desarrollo interno", TicketPriority.LOW)
    ]

    for code, title, description, category_name, priority in sample_tickets:
        category = next(item for item in categories if item.name == category_name)
        assignee = choose_assignee(db, category)
        db.add(
            Ticket(
                code=code,
                title=title,
                description=description,
                priority=priority,
                status=TicketStatus.ASSIGNED if assignee else TicketStatus.NEW,
                channel=TicketChannel.WEB,
                requester_id=requester.id,
                assignee_id=assignee.id if assignee else None,
                category_id=category.id
            )
        )

    db.commit()
