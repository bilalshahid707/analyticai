from sqlmodel import Session
from fastapi import Depends
from services import tenant_service
from core.database import get_session
from .auth_dependencies import get_current_user
from core.exceptions import ForbiddenException
from schemas.user_schemas import RoleEnum as UserRoles
from models.user_model import User
from typing import Annotated
from fastapi import Security

allowed_user_roles = [UserRoles.ADMIN, UserRoles.TENANT]


def verify_tenant_ownership(
    user=Depends(get_current_user),
    session: Session = Depends(get_session),
    tenant_id: int = None,
):
    if tenant_id is not None:
        tenant = tenant_service.get_tenant_by_id(session=session, tenant_id=tenant_id)

    if tenant.owner_id == user.id or tenant.owner_id == user.created_by:
        return tenant
    raise ForbiddenException(message="You do not have permission to edit this tenant")


def restrict_to(*allowed_roles):
    def dependency(
        user=Depends(get_current_user), session: Session = Depends(get_session)
    ):
        if user.role not in allowed_roles:
            raise ForbiddenException(message="You do not have permission")
        return user

    return dependency
