from database import Databasedep
from schemas.usersschema import PostUsers
from sqlalchemy import select, or_
from models.usermodel import Usersmodel
from pwdlib import PasswordHash
from fastapi import HTTPException
import jwt
from datetime import datetime, timedelta, timezone
from fastapi import Request, Response
import os
from dotenv import load_dotenv

load_dotenv()

hash_pass = PasswordHash.recommended()
EMAIL_ADMIN = {
    email.strip() for email in os.getenv("SUPERADMIN", "").split(",") if email.strip()
}

SECRET_KEY = os.getenv("SECRET_KEY", "")
ALGORITHM = os.getenv("ALGORITHM", "HS256")


def create_jwt(user_id, email, role, response: Response):
    payload = {
        "sub": str(user_id),
        "email": email,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)
    response.set_cookie(
        key="access_token",
        value=token,
        expires=datetime.now(timezone.utc) + timedelta(minutes=30),
        httponly=True,
        samesite="lax",
    )
    return token


def validation_jwt(request: Request):
    try:
        token = request.cookies.get("access_token")
        if token is None:
            raise HTTPException(401, "Not token")
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        if payload is None:
            raise HTTPException(401, "pls login")
        return payload["email"], payload["role"]
    except jwt.PyJWTError:
        raise HTTPException(401, "Токен не прошле проверку")


def hashed_password(password: str) -> str:
    return hash_pass.hash(password)


def verify_password(plain_password: str, hash_password: str) -> bool:
    return hash_pass.verify(plain_password, hash_password)


def all_user_from_db(db: Databasedep, limit: int, offset: int):
    query = select(Usersmodel).order_by().limit(limit).offset(offset)
    execute = db.execute(query)
    result = execute.scalars().all()

    return result


def user_for_patch_name(username, db: Databasedep):
    query = select(Usersmodel).where(Usersmodel.username == username)

    execute = db.execute(query)
    result = execute.scalar()

    return result


def user_from_db(email, username, db: Databasedep):
    query = select(Usersmodel).where(
        or_(Usersmodel.email == email, Usersmodel.username == username)
    )
    execute = db.execute(query)
    result = execute.scalar()

    return result


def user_email(email, db: Databasedep):
    query = select(Usersmodel).where(Usersmodel.email == email)
    execute = db.execute(query)
    result = execute.scalar()

    if result is None:
        raise HTTPException(404, "Not found")

    return result


def login_user(email, password, db: Databasedep):
    query = select(Usersmodel).where(Usersmodel.email == email)
    execute = db.execute(query)
    result = execute.scalar()

    if result is None:
        raise HTTPException(401, "Неверная почта или пароль")
    if not verify_password(password, result.password):
        raise HTTPException(401, "Неверная почта или пароль")

    return result


def register_in_db(request_body: PostUsers, db: Databasedep):
    role_user = "default_user"
    if request_body.email in EMAIL_ADMIN:
        role_user = "superadmin"
    create_users = request_body.model_dump(exclude={"password"})
    db_users = Usersmodel(
        **create_users, password=hashed_password(request_body.password), role=role_user
    )

    db.add(db_users)
    db.commit()
    db.refresh(db_users)

    return db_users
