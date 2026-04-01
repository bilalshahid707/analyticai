from sqlmodel import Session, select
from models.message_model import Message, MessageRole
from typing import List


def create_message(
    session: Session,
    tenant_id: int,
    content: str,
    role: MessageRole,
):
    new_message = Message(tenant_id=tenant_id, content=content, role=role)
    session.add(new_message)
    session.commit()
    session.refresh(new_message)
    return new_message


def get_messages_by_tenant_id(session: Session, tenant_id: int):
    stmt = (
        select(Message).where(Message.tenant_id == tenant_id).order_by(Message.id.asc())
    )
    messages = session.exec(stmt).all()
    return messages
