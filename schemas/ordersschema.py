from pydantic import BaseModel, ConfigDict
from enum import Enum
from fastapi import Query


class Status(str, Enum):
    NEW = "Новый"
    DELIVERING = "Доставляется"
    DELIVERED = "Доставлен"
    CANCELLED = "Отменен"


class GetOrders(BaseModel):
    name: str
    id: int
    user_id: int

    model_config = ConfigDict(from_attributes=True)


class PostOrders(BaseModel):
    name: str


class PatchOrderStatus(BaseModel):
    status: Status


class Pagination:
    def __init__(
        self,
        limit: int = Query(
            default=10, ge=1, le=100, description="Сколько записей нужно вернуть(вроде)"
        ),
        page: int = Query(default=1, ge=1, description="Сколько записей пропустить"),
    ):
        self.limit = limit
        self.offset = (page - 1) * limit
