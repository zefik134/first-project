from fastapi import APIRouter, Depends, HTTPException
from service.userservice import validation_jwt
from database import Databasedep
from service.userservice import user_email
from models.usermodel import Ordersmodel
from schemas.ordersschema import GetOrders, PostOrders, Status, Pagination
from service.ordersservice import orders_from_db
from schemas.usersschema import Roles
from sqlalchemy import update

orders = APIRouter(prefix="/orders", tags=["orders"])


@orders.get("")
def get_orders(db: Databasedep, pagination: Pagination = Depends()):
    order = orders_from_db(db, pagination.limit, pagination.offset)

    return order


@orders.post("/create_order", response_model=GetOrders)
def create_orders(payload: PostOrders, db: Databasedep, token=Depends(validation_jwt)):
    email, role = token
    user = user_email(email, db)
    if user is None:
        raise HTTPException(401, "Pls login")
    if role == Roles.COURIER or Roles.COURIER:
        raise HTTPException(403, "Создать заказ  могут только обычные юзеры")
    order = Ordersmodel(name=payload.name, user_id=user.id)

    db.add(order)
    db.commit()
    db.refresh(order)

    return order


@orders.patch("/take_order/{id}")
def patch_orders(id: int, db: Databasedep, token=Depends(validation_jwt)):
    email, role = token
    if role not in (Roles.COURIER, Roles.SUPERADMIN):
        raise HTTPException(403)
    id_courier = user_email(email, db)
    stmt = (
        update(Ordersmodel)
        .where(Ordersmodel.id == id, Ordersmodel.status == Status.NEW)
        .values(status=Status.DELIVERING, courier_id=id_courier.id)
        .returning(Ordersmodel)
    )
    exc = db.execute(stmt).scalar_one_or_none()
    if exc is None:
        raise HTTPException(404, "Такого заказа нет")
    db.commit()

    return exc


@orders.patch("/finish_order/{id}")
def finish_orders(id: int, db: Databasedep, token=Depends(validation_jwt)):
    email, role = token
    if role not in (Roles.COURIER, Roles.SUPERADMIN):
        raise HTTPException(403)
    courier = user_email(email, db)
    stmt = (
        update(Ordersmodel)
        .where(
            Ordersmodel.courier_id == courier.id,
            Ordersmodel.id == id,
            Ordersmodel.status == Status.DELIVERING,
        )
        .values(status=Status.DELIVERED)
        .returning(Ordersmodel)
    )
    order = db.execute(stmt).scalar_one_or_none()
    if order is None:
        raise HTTPException(404, "Заказа нет")
    db.commit()
    db.refresh(order)
    return order


@orders.patch("/canceled_orders/{id}")
def canceled_orders(id: int, db: Databasedep, token=Depends(validation_jwt)):
    email, _ = token
    user = user_email(email, db)
    if user.role != Roles.USER:
        raise HTTPException(403, "Пользователь должен быть обычным юзером")
    stmt = (
        update(Ordersmodel)
        .where(
            Ordersmodel.id == id,
            Ordersmodel.user_id == user.id,
            Ordersmodel.status == Status.NEW,
        )
        .values(status=Status.CANCELLED)
        .returning(Ordersmodel)
    )
    order = db.execute(stmt).scalar_one_or_none()
    if order is None:
        db.rollback()
        raise HTTPException(404, "Заказа нет или его нельзя отменить")
    db.commit()
    return order
