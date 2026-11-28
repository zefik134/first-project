from sqlalchemy.orm import sessionmaker, Session, DeclarativeBase
from sqlalchemy import create_engine
from fastapi import Depends
from typing import Annotated


class Base(DeclarativeBase):
    pass


databaseurl = "postgresql+psycopg2://postgres:postgres@localhost:5432/new_test"
engine = create_engine(databaseurl)
Sessionlocal = sessionmaker(bind=engine)


def get_db():
    with Sessionlocal() as session:
        yield session


Databasedep = Annotated[Session, Depends(get_db)]
