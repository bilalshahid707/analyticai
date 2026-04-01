from enum import Enum
from datetime import datetime
from sqlmodel import Relationship, SQLModel, Field, ForeignKey, Column


class RoleEnum(str, Enum):
    ADMIN = "admin"
    TENANT = "tenant"
    MEMBER = "member"


class User(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    username: str = Field(default=None, nullable=False, unique=True)
    password: str = Field(nullable=False)
    created_by: int = Field(
        default=None,
        sa_column=Column(ForeignKey("user.id", ondelete="CASCADE"), nullable=True),
    )
    role: RoleEnum = Field(default=RoleEnum.TENANT)
    created_at: datetime = Field(default_factory=datetime.now)
    tenant: "Tenant" = Relationship(back_populates="members")
