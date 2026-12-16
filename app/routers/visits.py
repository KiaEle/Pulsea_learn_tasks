from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Visit, Membership
from app.schemas import VisitCreateResponse, VisitResponse
from app.services import get_active_membership

router = APIRouter()


@router.post(
    "/clients/{client_id}/visits",
    response_model=VisitCreateResponse,
    status_code=201
)
def register_visit(client_id: int, db: Session = Depends(get_db)):
    membership = get_active_membership(db, client_id)

    if membership is None:
        raise HTTPException(
            status_code=400,
            detail="Нет активного абонемента"
        )

    if membership.remaining_visits is not None:
        membership.remaining_visits -= 1

    visit = Visit(
        membership_id=membership.id
    )

    db.add(visit)
    db.commit()

    return VisitCreateResponse(
        remaining_visits=membership.remaining_visits
    )


@router.get(
    "/clients/{client_id}/visits",
    response_model=list[VisitResponse]
)
def get_visits(client_id: int, db: Session = Depends(get_db)):
    query = (
        select(Visit)
        .join(Membership)
        .where(Membership.client_id == client_id)
        .order_by(Visit.visited_at.desc(), Visit.id.desc())
    )

    visits = db.scalars(query).all()

    return visits
