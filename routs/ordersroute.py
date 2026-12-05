from fastapi import APIRouter, Depends, HTTPException
from service.userservice import validation_jwt
from database import Databasedep
from service.userservice import user_email
from models.usermodel import Ordersmodel
from schemas.ordersschema import GetOrders, PostOrders, PatchOrderStatus, Status
from service.ordersservice import orders_from_db, orders_from_db_id
from schemas.usersschema import Roles

orders = APIRouter(prefix="/orders", tags=["orders"])


@orders.get("")
def get_orders(db: Databasedep):
    order = orders_from_db(db)

    return order


@orders.post("/create_order", response_model=GetOrders)
def create_orders(payload: PostOrders, db: Databasedep, token=Depends(validation_jwt)):
    email, _ = token
    user = user_email(email, db)
    if user is None:
        raise HTTPException(401, "Pls login")
    order = Ordersmodel(name=payload.name, user_id=user.id)

    db.add(order)
    db.commit()
    db.refresh(order)

    return order


@orders.patch("/take_order/{id}")
def patch_orders(id: int, db: Databasedep, token=Depends(validation_jwt)):
    email, role = token
    if role != Roles.COURIER and role != Roles.SUPERADMIN:
        raise HTTPException(401)
    order = orders_from_db_id(id, db)
    if order is None:
        raise HTTPException(401, "Orders not found")
    if order.status != Status.NEW:
        raise HTTPException(401, "Возьмите другой заказ, этот заказ уже взяли")
    id_courier = user_email(email, db)
    order.courier_id = id_courier.id
    order.status = Status.DELIVERING
    db.add(order)
    db.commit()
    db.refresh(order)

    return order
