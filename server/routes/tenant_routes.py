from fastapi import APIRouter, Depends, UploadFile
from fastapi.responses import JSONResponse
from sqlmodel import Session
from core.database import get_session
from dependencies.auth_dependencies import get_current_user
from dependencies.tenant_dependencies import verify_tenant_ownership, restrict_to
from schemas.user_schemas import RoleEnum as UserRoles
from models.user_model import User
from services import tenant_service
from services import conversation_service
from schemas.tenant_schemas import ReadTenant, UpdateTenant
from schemas.user_schemas import CreateUser, ReadUser, CreateMember
from schemas.chat_schemas import ChatInput, ChatResponse
from fastapi import Security, HTTPException
from typing import Annotated
from fastapi.sse import EventSourceResponse, ServerSentEvent
from services import embedding_service


router = APIRouter()


@router.get(
    "/me", summary="get tenant details of the current user", response_model=ReadTenant
)
def get_my_tenant_profile(
    current_user: Annotated[
        User, Security(get_current_user, scopes=["tenant", "admin"])
    ],
    session: Session = Depends(get_session),
):

    return tenant_service.get_tenant_by_owner_id(
        session=session, owner_id=current_user.id
    )


@router.patch(
    "/tenants/{tenant_id}",
    summary="update tenant details of the current tenant",
    response_model=ReadTenant,
)
def update_tenant_by_id(
    user: Annotated[User, Security(get_current_user, scopes=["tenant", "admin"])],
    tenant_data: UpdateTenant,
    tenant=Depends(verify_tenant_ownership),
    session: Session = Depends(get_session),
):

    return tenant_service.update_tenant_by_id(
        session=session, tenant_id=tenant.id, tenant_data=tenant_data
    )


@router.patch(
    "/tenants/{tenant_id}/logo",
    summary="update tenant logo",
    response_model=ReadTenant,
)
async def update_tenant_logo(
    user: Annotated[User, Security(get_current_user, scopes=["tenant", "admin"])],
    file: UploadFile,
    tenant=Depends(verify_tenant_ownership),
    session: Session = Depends(get_session),
):

    file_content = await file.read()
    return tenant_service.update_tenant_logo(
        session=session,
        tenant_id=tenant.id,
        file_content=file_content,
        content_type=file.content_type,
    )


@router.post(
    "/tenants/{tenant_id}/members",
    summary="create a new member for the tenant",
    response_model=ReadUser,
)
def create_member(
    user: Annotated[User, Security(get_current_user, scopes=["tenant", "admin"])],
    member_data: CreateMember,
    tenant=Depends(verify_tenant_ownership),
    session: Session = Depends(get_session),
):
    return tenant_service.create_member(
        session=session,
        member_data=member_data,
        created_by=user.id,
    )


@router.get(
    "/tenants/{tenant_id}/members",
    summary="get all members for the tenant",
    response_model=list[ReadUser],
)
def get_tenant_members(
    user: Annotated[User, Security(get_current_user, scopes=["tenant", "admin"])],
    tenant=Depends(verify_tenant_ownership),
    session: Session = Depends(get_session),
):
    return tenant_service.get_tenant_members(session=session, tenant_id=tenant.id)


@router.delete(
    "/tenants/{tenant_id}/members/{user_id}",
    summary="delete a member from the tenant",
)
def delete_member(
    user_id: int,
    user: Annotated[User, Security(get_current_user, scopes=["tenant", "admin"])],
    tenant=Depends(verify_tenant_ownership),
    session: Session = Depends(get_session),
):
    tenant_service.delete_member(session=session, user_id=user_id)
    return {"detail": "Member deleted successfully"}


@router.post(
    "/tenants/{tenant_id}/assets",
    summary="upload a new asset for the tenant",
    response_class=EventSourceResponse,
)
async def upload_asset(
    file: UploadFile,
    user: Annotated[
        User, Security(get_current_user, scopes=["tenant", "admin", "member"])
    ],
    tenant=Depends(verify_tenant_ownership),
    session: Session = Depends(get_session),
):
    try:
        yield ServerSentEvent(data="uploading", event="{'status': 'success'}")
        asset = await tenant_service.upload_asset(
            session=session,
            tenant_id=tenant.id,
            file=file,
        )
        yield ServerSentEvent(data="processing", event="{'status': 'success'}")
        await embedding_service.process_and_store_embeddings(
            file=file, tenant_id=tenant.id, asset_id=asset.id, session=session
        )
        yield ServerSentEvent(data="processed", event="{'status': 'success'}")
    except Exception as e:
        yield ServerSentEvent(data=e, event="{'status': 'error'}")


@router.get(
    "/{tenant_id}/assets/{asset_id}",
    summary="get the URL for a specific asset",
)
def get_asset_url(
    asset_id: int,
    user: Annotated[
        User, Security(get_current_user, scopes=["tenant", "admin", "member"])
    ],
    tenant=Depends(verify_tenant_ownership),
    session: Session = Depends(get_session),
):
    return tenant_service.get_asset_url(session=session, asset_id=asset_id)


@router.post("/{tenant_id}/chat", summary="chat with the AI agent")
def reply(
    user: Annotated[
        User, Security(get_current_user, scopes=["tenant", "admin", "member"])
    ],
    message: ChatInput,
    tenant=Depends(verify_tenant_ownership),
    session: Session = Depends(get_session),
):
    return conversation_service.reply(
        session=session, tenant_id=tenant.id, message=message.message
    )


@router.get("/{tenant_id}/conversation", summary="Get case conversation")
def get_case_conversation(
    user: Annotated[
        User, Security(get_current_user, scopes=["tenant", "admin", "member"])
    ],
    session: Session = Depends(get_session),
    tenant=Depends(verify_tenant_ownership),
):
    """Retrieve the conversation history for a case."""
    conversation = conversation_service.get_tenant_conversation(
        tenant_id=tenant.id, session=session
    )
    return JSONResponse(
        content={
            "status": "success",
            "data": [message.model_dump(mode="json") for message in conversation],
        }
    )
