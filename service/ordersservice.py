from sqlalchemy import select
from database import Databasedep
from models.usermodel import Ordersmodel


def orders_from_db(db: Databasedep, limit: int, offset: int):
    orders = (
        select(Ordersmodel).order_by(Ordersmodel.id.desc()).limit(limit).offset(offset)
    )

    return db.execute(orders).scalars().all()


def orders_from_db_id(id: int, db: Databasedep):
    order = db.scalar(select(Ordersmodel).where(Ordersmodel.id == id))

    return order
