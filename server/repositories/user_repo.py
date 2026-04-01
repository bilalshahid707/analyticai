from sqlmodel import Session, select
from schemas.user_schemas import CreateUser
from models.user_model import User, RoleEnum
from core.exceptions import NotFoundException


def create_user(
    session: Session,
    username: str,
    hashed_password: str,
    role: str = RoleEnum.TENANT,
    created_by: int = None,
):
    user = User(
        username=username,
        password=hashed_password,
        role=role,
        created_by=created_by,
    )
    session.add(user)
    session.flush()
    session.refresh(user)
    return user


def get_user_by_username(session: Session, username: str):
    stmt = select(User).filter(User.username == username)
    user = session.exec(stmt).first()
    if not user:
        raise NotFoundException()
    return user


def delete_user_by_id(session: Session, user_id: int):
    user = session.exec(select(User).filter(User.id == user_id)).first()
    if not user:
        raise NotFoundException(message="User not found")
    session.delete(user)
    session.commit()
