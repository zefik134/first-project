from pydantic import BaseModel, Field, ConfigDict
from enum import Enum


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
