from helpers.chat_completion import ChatCompletion
from sqlmodel import Session
from repositories import message_repo


def reply(session: Session, tenant_id: int, message: str):
    message_repo.create_message(session, tenant_id, message, "user")
    response = ChatCompletion().reply(message, tenant_id)
    message_repo.create_message(
        session=session,
        tenant_id=tenant_id,
        content=response.response,
        role="assistant",
    )
    return response


def get_tenant_conversation(session: Session, tenant_id: int):
    return message_repo.get_messages_by_tenant_id(session=session, tenant_id=tenant_id)
