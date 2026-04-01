from enum import Enum
from datetime import datetime
from sqlmodel import Relationship, SQLModel, Field, ForeignKey, Column


class Tenant(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    name: str = Field(nullable=False, unique=True)
    logo_url: str | None = Field(default=None)
    total_members: int = Field(default=1)
    owner_id: int = Field(
        sa_column=Column(ForeignKey("user.id", ondelete="CASCADE"), nullable=False),
    )
    created_at: datetime = Field(default_factory=datetime.now)
    assets: list["Asset"] = Relationship(back_populates="tenant")
    members: list["User"] = Relationship(back_populates="tenant")
