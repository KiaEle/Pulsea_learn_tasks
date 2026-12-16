from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import Base, engine, SessionLocal
from app.routers import plans, clients, memberships, visits
from app.services import init_plans


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        init_plans(db)

    yield


app = FastAPI(
    title="Pulsea",
    description="Backend для управления фитнес-клубом",
    version="1.0.0",
    lifespan=lifespan
)

app.include_router(plans.router)
app.include_router(clients.router)
app.include_router(memberships.router)
app.include_router(visits.router)