from sqlmodel import SQLModel, Field, Relationship, ForeignKey, Column
from enum import Enum


class AssetStatus(Enum):
    uploading = "uploading"
    processed = "processed"


class Asset(SQLModel, table=True):
    id: int = Field(primary_key=True)
    tenant_id: int = Field(
        default=None,
        sa_column=Column(ForeignKey("tenant.id", ondelete="CASCADE"), nullable=False),
    )
    asset_key: str = Field(nullable=False)
    tenant: "Tenant" = Relationship(back_populates="assets")
    status: AssetStatus = Field(default=AssetStatus.uploading)
    is_extracted: bool = Field(default=False)
