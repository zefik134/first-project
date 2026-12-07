from fastapi import APIRouter, HTTPException, Depends, Response
from database import Databasedep
from schemas.usersschema import (
    PostUsers,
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
from sqlalchemy import update
from models.usermodel import Usersmodel
from sqlalchemy.exc import IntegrityError
from schemas.ordersschema import Pagination

users = APIRouter(prefix="/users", tags=["users"])


@users.get("/get_all")
def users_get(db: Databasedep, pagination: Pagination = Depends()):
    return all_user_from_db(db, pagination.limit, pagination.offset)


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


@users.delete("/logout")
def users_logout(response: Response):
    response.delete_cookie("access_token", httponly=True, samesite="lax")
    return (204, "No content")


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
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Такой пользователь уже есть")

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
