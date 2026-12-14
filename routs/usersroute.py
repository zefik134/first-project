from fastapi import APIRouter, HTTPException, Depends, Response
from database import Databasedep
from schemas.usersschema import (
    PostUsers,
    LoginUsers,
    PatchPassword,
    PatchUsers,
    PatchRole,
    Roles,
    Users,
)
from service.userservice import (
    user_from_db,
    register_in_db,
    all_user_from_db,
    login_user,
    create_jwt,
    user_email,
    validation_jwt,
    verify_password,
    hashed_password,
)
from sqlalchemy import update
from models.usermodel import Usersmodel
from sqlalchemy.exc import IntegrityError
from schemas.ordersschema import Pagination

users = APIRouter(prefix="/users", tags=["users"])


@users.get("/get_all")
def users_get(db: Databasedep, pagination: Pagination = Depends()):
    return all_user_from_db(db, pagination.limit, pagination.offset)


@users.post("/register", response_model=Users)
def users_post(payload: PostUsers, db: Databasedep):
    user_email_and_username = user_from_db(payload.email, payload.username, db)
    if user_email_and_username is not None:
        raise HTTPException(
            409, "Bad request(пользователь с таким ником или почтой уже есть)"
        )
    return register_in_db(payload, db)


@users.post("/login")
def users_login(login: LoginUsers, db: Databasedep, response: Response):
    user_in_db = login_user(login.email, login.password, db)
    jwt = create_jwt(user_in_db.id, user_in_db.email, user_in_db.role, response)
    return jwt


@users.delete("/logout", status_code=204)
def users_logout(response: Response):
    response.delete_cookie("access_token", httponly=True, samesite="lax")
    return None


@users.patch("/patch_data_user", response_model=Users)
def patch_user(payload: PatchUsers, db: Databasedep, token=Depends(validation_jwt)):
    email, _ = token
    current_email = user_email(email, db)

    slovar = payload.model_dump(exclude_unset=True)
    for key, value in slovar.items():
        setattr(current_email, key, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Такой пользователь уже есть")

    return current_email


@users.patch("/password", response_model=Users)
def password_patch(
    payload: PatchPassword, db: Databasedep, token=Depends(validation_jwt)
):
    email, _ = token
    current_email = user_email(email, db)
    if payload.password == payload.new_password:
        raise HTTPException(400, "Новый пароль должен отличаться")
    if not verify_password(payload.password, current_email.password):
        raise HTTPException(401, "Неправильный пароль")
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
        raise HTTPException(403, "Недостаточно прав")
    stmt = (
        update(Usersmodel)
        .where(Usersmodel.email == email)
        .values(role=payload.role)
        .returning(Usersmodel)
    )
    updater_user = db.execute(stmt).scalar_one_or_none()
    db.commit()
    if updater_user is None:
        raise HTTPException(404, "Пользователь не найден")
    return updater_user
