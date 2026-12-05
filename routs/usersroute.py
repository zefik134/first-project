from fastapi import APIRouter, HTTPException, Depends, Response, Request
from database import Databasedep
from schemas.usersschema import (
    PostUsers,
    Users,
    LoginUsers,
    PatchPassword,
    PatchUsers,
    PatchRole,
    Roles,
)
from service.userservice import (
    user_from_db,
    register_in_db,
    all_user_from_db,
    login_user,
    create_jwt,
    user_email,
    validation_jwt,
    user_for_patch_name,
    verify_password,
    hashed_password,
)
from datetime import datetime, timezone, timedelta
from models.usermodel import Usersmodel

users = APIRouter(prefix="/users", tags=["users"])


@users.get("/get_all")
def users_get(db: Databasedep):
    return all_user_from_db(db)


@users.get("/token_validation")
def get_user_from_token(db: Databasedep, token=Depends(validation_jwt)):
    email, _ = token
    return user_email(email, db)


@users.post("/register", response_model=PostUsers)
def users_post(payload: PostUsers, db: Databasedep):
    user_email_and_username = user_from_db(payload.email, payload.username, db)
    if user_email_and_username is not None:
        raise HTTPException(
            401, "Bad request(пользователь с таким ником или почтой уже есть)"
        )
    return register_in_db(payload, db)


@users.post("/login")
def users_login(login: LoginUsers, db: Databasedep, response: Response):
    user_in_db = login_user(login.email, login.password, db)
    jwt = create_jwt(user_in_db.id, user_in_db.email, user_in_db.role, response)
    return jwt


@users.patch("/patch_data_user", response_model=PatchUsers)
def patch_user(payload: PatchUsers, db: Databasedep, token=Depends(validation_jwt)):
    email, _ = token
    current_email = user_email(email, db)

    validate = user_for_patch_name(payload.username, db)

    if validate is not None and current_email.username != payload.username:
        raise HTTPException(401, "Такой пользователь уже есть")

    slovar = payload.model_dump(exclude_unset=True)

    for key, value in slovar.items():
        setattr(current_email, key, value)

    db.commit()
    db.refresh(current_email)

    return current_email


@users.patch("/password", response_model=PostUsers)
def password_patch(
    payload: PatchPassword, db: Databasedep, token=Depends(validation_jwt)
):
    email, _ = token
    current_email = user_email(email, db)
    if payload.password is not None:
        if not verify_password(payload.password, current_email.password):
            raise HTTPException(401, "Неправильный пароль")
    if payload.password is not None:
        current_email.password = hashed_password(payload.new_password)

    db.commit()
    db.refresh(current_email)

    return current_email


@users.patch("/patch_role_user/{email}")
def role_patch(
    email: str, payload: PatchRole, db: Databasedep, token=Depends(validation_jwt)
):
    _, role = token
    if role != Roles.SUPERADMIN:
        raise HTTPException(401, "Недостаточно прав")
    current_user = user_email(email, db)
    current_user.role = payload.role
    db.commit()
    db.refresh(current_user)
    return current_user
