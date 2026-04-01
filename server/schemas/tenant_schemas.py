from pydantic import BaseModel
from datetime import datetime
from schemas.asset_schemas import AssetRead
from typing import Optional


class CreateTenant(BaseModel):
    name: str
    owner_id: int


class ReadTenant(BaseModel):
    id: int
    name: str
    logo_url: str | None
    total_members: int
    owner_id: int
    created_at: datetime
    assets: list["AssetRead"] = []


class UpdateTenant(BaseModel):
    name: Optional[str] = None
    logo_url: Optional[str] = None
    total_members: Optional[int] = None
