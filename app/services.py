from datetime import date

from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from app.models import Plan, Membership

def init_plans(db: Session):
    plans = [
        Plan(
            id=1,
            name="Разовое",
            visits_limit=1,
            duration_days=7,
            price=1000
        ),
        Plan(
            id=2,
            name="8 занятий",
            visits_limit=8,
            duration_days=30,
            price=6000
        ),
        Plan(
            id=3,
            name="Безлимит",
            visits_limit=None,
            duration_days=30,
            price=9000
        )
    ]

    for plan in plans:
        if db.get(Plan, plan.id) is None:
            db.add(plan)

    db.commit()

def get_active_membership(db: Session, client_id: int):
    today = date.today()

    query = select(Membership).where(
        Membership.client_id == client_id,
        Membership.start_date <= today,
        Membership.end_date >= today,
        or_(
            Membership.remaining_visits > 0,
            Membership.remaining_visits.is_(None)
        )
    )

    membership = db.scalar(query)

    return membership