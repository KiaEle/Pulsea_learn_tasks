from datetime import date, datetime

from sqlalchemy import Integer, String, ForeignKey, Date, DateTime
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


# Тарифы
class Plan(Base):
    __tablename__ = "plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    visits_limit: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_days: Mapped[int] = mapped_column(Integer, nullable=False)
    price: Mapped[int] = mapped_column(Integer, nullable=False)


# Клиенты
class Client(Base):
    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    phone: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        unique=True
    )


# Абонементы
class Membership(Base):
    __tablename__ = "memberships"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    client_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("clients.id"),
        nullable=False
    )

    plan_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("plans.id"),
        nullable=False
    )

    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, nullable=False)
    remaining_visits: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True
    )


# Посещения
class Visit(Base):
    __tablename__ = "visits"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    membership_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("memberships.id"),
        nullable=False
    )

    visited_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        nullable=False
    )