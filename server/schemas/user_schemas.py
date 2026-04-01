from enum import Enum
from typing import Optional

from pydantic import BaseModel


class RoleEnum(str, Enum):
    ADMIN = "admin"
    TENANT = "tenant"
    MEMBER = "member"


class CreateUser(BaseModel):
    username: str
    password: str
    role: RoleEnum = RoleEnum.TENANT


class CreateMember(CreateUser):
    role: RoleEnum = RoleEnum.MEMBER


class ReadUser(BaseModel):
    id: int
    username: str
