from database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey


class Usersmodel(Base):
    __tablename__ = "Users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(unique=True)
    email: Mapped[str] = mapped_column(unique=True)
    age: Mapped[str]
    city: Mapped[str]
    password: Mapped[str]
    phone_number: Mapped[str]

    orders: Mapped[list["Ordersmodel"]] = relationship(back_populates="owners")


class Ordersmodel(Base):
    __tablename__ = "Orders"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str]
    user_id: Mapped[int] = mapped_column(ForeignKey("Users.id"))

    owners: Mapped["Usersmodel"] = relationship(back_populates="orders")
