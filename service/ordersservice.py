from sqlalchemy import select
from database import Databasedep
from models.usermodel import Ordersmodel


def orders_from_db(db: Databasedep):
    user = db.scalars(select(Ordersmodel)).all()

    return user


def orders_from_db_id(id: int, db: Databasedep):
    order = db.scalar(select(Ordersmodel).where(Ordersmodel.id == id))

    return order
