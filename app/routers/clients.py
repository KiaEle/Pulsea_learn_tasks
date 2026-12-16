from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Client
from app.schemas import ClientCreate, ClientResponse, ClientDetailResponse
from app.services import get_active_membership


router = APIRouter()


@router.post("/clients", response_model=ClientResponse, status_code=201)
def create_client(client: ClientCreate, db: Session = Depends(get_db)):
    existing_client = db.scalar(
        select(Client).where(Client.phone == client.phone)
    )

    if existing_client:
        raise HTTPException(
            status_code=409,
            detail="Клиент с таким телефоном уже существует"
        )

    new_client = Client(
        name=client.name,
        phone=client.phone
    )

    db.add(new_client)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Клиент с таким телефоном уже существует"
        )

    db.refresh(new_client)

    return new_client

@router.get("/clients/{client_id}", response_model=ClientDetailResponse)
def get_client(client_id: int, db: Session = Depends(get_db)):
    client = db.get(Client, client_id)

    if client is None:
        raise HTTPException(
            status_code=404,
            detail="Клиент не найден"
        )

    membership = get_active_membership(db, client_id)

    return ClientDetailResponse(
        id=client.id,
        name=client.name,
        phone=client.phone,
        active_membership=membership
    )

@router.get("/clients", response_model=ClientDetailResponse)
def get_client_by_phone(
    phone: str = Query(pattern=r"^\+?[0-9]{10,15}$"),
    db: Session = Depends(get_db)
):
    client = db.scalar(
        select(Client).where(Client.phone == phone)
    )

    if client is None:
        raise HTTPException(
            status_code=404,
            detail="Клиент не найден"
        )

    membership = get_active_membership(db, client.id)

    return ClientDetailResponse(
        id=client.id,
        name=client.name,
        phone=client.phone,
        active_membership=membership
    )