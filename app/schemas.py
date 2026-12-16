from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


# Тарифы - схема тарифов
class PlanResponse(BaseModel):
    id: int
    name: str
    visits_limit: int | None
    duration_days: int
    price: int

    model_config = ConfigDict(from_attributes=True)


# Клиенты - схема создания клиента и валидация телефона
class ClientCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    phone: str = Field(pattern=r"^\+?[0-9]{10,15}$")

    model_config = ConfigDict(str_strip_whitespace=True)

# Схема ответа клиента
class ClientResponse(BaseModel):
    id: int
    name: str
    phone: str

    model_config = ConfigDict(from_attributes=True)


# Абонементы
class MembershipCreate(BaseModel):
    plan_id: int = Field(gt=0)


class MembershipResponse(BaseModel):
    id: int
    client_id: int
    plan_id: int
    start_date: date
    end_date: date
    remaining_visits: int | None

    model_config = ConfigDict(from_attributes=True)


# Клиент с активным абонементом
class ClientDetailResponse(ClientResponse):
    active_membership: MembershipResponse | None


# Посещения
class VisitResponse(BaseModel):
    id: int
    membership_id: int
    visited_at: datetime

    model_config = ConfigDict(from_attributes=True)


class VisitCreateResponse(BaseModel):
    remaining_visits: int | None
