from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Client, Plan, Membership
from app.schemas import MembershipCreate, MembershipResponse
from app.services import get_active_membership


router = APIRouter()


@router.post(
    "/clients/{client_id}/memberships",
    response_model=MembershipResponse,
    status_code=201
)
def create_membership(
    client_id: int,
    membership: MembershipCreate,
    db: Session = Depends(get_db)
):
    client = db.get(Client, client_id)

    if client is None:
        raise HTTPException(
            status_code=404,
            detail="Клиент не найден"
        )

    plan = db.get(Plan, membership.plan_id)

    if plan is None:
        raise HTTPException(
            status_code=404,
            detail="Тариф не найден"
        )

    active_membership = get_active_membership(db, client_id)

    if active_membership is not None:
        raise HTTPException(
            status_code=409,
            detail="У клиента уже есть активный абонемент"
        )

    start_date = date.today()
    end_date = start_date + timedelta(days=plan.duration_days)

    new_membership = Membership(
        client_id=client.id,
        plan_id=plan.id,
        start_date=start_date,
        end_date=end_date,
        remaining_visits=plan.visits_limit
    )

    db.add(new_membership)
    db.commit()
    db.refresh(new_membership)

    return new_membership