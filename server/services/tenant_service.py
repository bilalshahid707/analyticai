from repositories import tenant_repo, user_repo
from sqlmodel import Session, select
from helpers.file_uploader import (
    upload_file_to_s3,
    get_presigned_url_from_s3,
    get_file_from_s3,
)
from core.exceptions import AppException
from schemas.tenant_schemas import UpdateTenant
from schemas.user_schemas import CreateUser, RoleEnum
from helpers.security import get_password_hash
from helpers.csv_parser import parse_csv
import os
from dotenv import load_dotenv
from fastapi import UploadFile
from models.user_model import User
from helpers.text_splitter import text_splitter
from services import embedding_service

load_dotenv(override=True)


def get_tenant_by_owner_id(session: Session, owner_id: int):
    return tenant_repo.get_tenant_by_owner_id(session, owner_id)


def get_tenant_by_id(session: Session, tenant_id: int):
    return tenant_repo.get_tenant_by_id(session, tenant_id)


def update_tenant_by_id(session: Session, tenant_id: int, tenant_data):
    return tenant_repo.update_tenant_by_id(session, tenant_id, tenant_data)


def update_tenant_logo(
    session: Session, tenant_id: int, file_content: bytes, content_type: str
):
    logo_key = f"tenants/{tenant_id}/logo"
    upload_file_to_s3(key=logo_key, content=file_content, content_type=content_type)

    tenant = tenant_repo.update_tenant_by_id(
        session,
        tenant_id,
        tenant_data=UpdateTenant(
            logo_url=f"{os.environ.get('R2_PUBLIC_URL')}/{logo_key}"
        ),
    )
    return tenant


def create_member(session: Session, member_data: CreateUser, created_by: int):

    hashed_password = get_password_hash(member_data.password)

    user = user_repo.create_user(
        session=session,
        username=member_data.username,
        hashed_password=hashed_password,
        role=member_data.role,
        created_by=created_by,
    )
    session.commit()
    return user


def delete_member(session: Session, user_id: int):
    user_repo.delete_user_by_id(session, user_id)


def get_tenant_members(session: Session, tenant_id: int):
    tenant = tenant_repo.get_tenant_by_id(session, tenant_id)
    members = session.exec(
        select(User).filter(User.created_by == tenant.owner_id)
    ).all()
    return members


async def upload_asset(session: Session, tenant_id: int, file: UploadFile):
    file_content = await file.read()
    upload_file_to_s3(
        key=file.filename, content=file_content, content_type=file.content_type
    )
    return tenant_repo.upload_asset(session, tenant_id, file.filename)


def get_asset_url(session: Session, asset_id: int):
    asset = tenant_repo.get_asset_by_id(session, asset_id)
    return get_presigned_url_from_s3(asset.asset_key)


def process_asset(session: Session, asset_id: int):
    asset = tenant_repo.get_asset_by_id(session, asset_id)
    if not asset:
        raise AppException(message="Asset not found", status_code=404)

    file = get_file_from_s3(asset.asset_key)

    embedding_service.process_and_store_embeddings(
        file=file, tenant_id=asset.tenant_id, asset_id=asset.id, session=session
    )

    return {"detail": "Asset processed successfully"}
