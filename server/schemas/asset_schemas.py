from pydantic import BaseModel


class AssetRead(BaseModel):
    id: int
    asset_key: str
