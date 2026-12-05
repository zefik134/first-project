from pydantic import BaseModel, Field, EmailStr, ConfigDict
from enum import Enum


class Roles(str, Enum):
    USER = "default_user"
    SUPERADMIN = "superadmin"
    COURIER = "courier"


class Users(BaseModel):
    username: str = Field(
        min_length=3, max_length=20, description="Требование к юзернейму"
    )
    email: EmailStr
    age: int = Field(ge=20, le=80, description="Требование к возрасту")
    city: str


class PostUsers(Users):
    password: str
    phone_number: str


class LoginUsers(BaseModel):
    email: EmailStr
    password: str


class PatchUsers(BaseModel):
    username: str = Field(
        min_length=3, max_length=20, description="Требование к юзернейму"
    )
    age: int = Field(ge=20, le=80, description="Требование к возрасту")
    city: str


class PatchPassword(BaseModel):
    password: str
    new_password: str

    model_config = ConfigDict(from_attributes=True)


class PatchRole(BaseModel):
    role: Roles
