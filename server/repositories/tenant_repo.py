from sqlmodel import Session, select
from models.tenant_model import Tenant
from models.asset_model import Asset
from core.exceptions import NotFoundException
from schemas.tenant_schemas import UpdateTenant


def create_tenant(session: Session, name: str, owner_id: int):
    tenant = Tenant(name=name, owner_id=owner_id)
    session.add(tenant)
    session.flush()
    session.refresh(tenant)
    return tenant


def get_tenant_by_owner_id(session: Session, owner_id: int):
    tenant = session.exec(select(Tenant).filter(Tenant.owner_id == owner_id)).first()

    if not tenant:
        raise NotFoundException(message="No tenant found for this user")
    return tenant


def update_tenant_by_id(session: Session, tenant_id: int, tenant_data: UpdateTenant):
    tenant = get_tenant_by_id(session, tenant_id)

    tenant_data = tenant_data.model_dump(exclude_unset=True)

    for key, value in tenant_data.items():
        setattr(tenant, key, value)

    session.add(tenant)
    session.commit()
    session.refresh(tenant)
    return tenant


def get_tenant_by_id(session: Session, tenant_id: int):
    tenant = session.exec(select(Tenant).filter(Tenant.id == tenant_id)).first()
    if not tenant:
        raise NotFoundException(message="Tenant not found")
    return tenant


def upload_asset(session: Session, tenant_id: int, asset_key: str):

    asset = Asset(
        tenant_id=tenant_id,
        asset_key=asset_key,
    )

    session.add(asset)
    session.commit()
    session.refresh(asset)
    return asset


def get_asset_by_id(session: Session, asset_id: int):
    asset = session.exec(select(Asset).filter(Asset.id == asset_id)).first()
    if not asset:
        raise NotFoundException(message="Asset not found")
    return asset
