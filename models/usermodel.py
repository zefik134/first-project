from database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from schemas.ordersschema import Status


class Usersmodel(Base):
    __tablename__ = "Users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(unique=True)
    email: Mapped[str] = mapped_column(unique=True)
    role: Mapped[str] = mapped_column(
        default="default_user", server_default="default_user"
    )
    age: Mapped[str]
    city: Mapped[str]
    password: Mapped[str]
    phone_number: Mapped[str]

    orders: Mapped[list["Ordersmodel"]] = relationship(
        back_populates="owners", foreign_keys="Ordersmodel.user_id"
    )


class Ordersmodel(Base):
    __tablename__ = "Orders"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str]
    status: Mapped[str] = mapped_column(
        default=Status.NEW.value, server_default=Status.NEW.value
    )
    user_id: Mapped[int | None] = mapped_column(ForeignKey("Users.id"))
    courier_id: Mapped[int] = mapped_column(ForeignKey("Users.id"), nullable=True)

    owners: Mapped["Usersmodel"] = relationship(
        back_populates="orders", foreign_keys=[user_id]
    )
