import os
from typing import Annotated, List

import jwt
from jwt.exceptions import InvalidTokenError
from sqlmodel import Session

from core.exceptions import ForbiddenException, UnauthorizedException
from fastapi.security import OAuth2PasswordBearer, SecurityScopes
from fastapi import Depends
from schemas.auth_schemas import TokenData
from repositories import user_repo
from core.database import get_session

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/signin",
    scopes={
        "admin": "Admin access",
        "tenant": "Tenant access",
        "member": "Member access",
    },
)

SECRET_KEY = os.environ.get("SECRET_KEY")
ALGORITHM = os.environ.get("ALGORITHM")


def get_current_user(
    security_scopes: SecurityScopes,
    token: Annotated[str, Depends(oauth2_scheme)],
    session: Session = Depends(get_session),
):
    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM],
        )

        username = payload.get("sub")
        if username is None:
            raise UnauthorizedException(message="Could not validate credentials")

        scope: str = payload.get("scopes", "")
        token_scopes = scope.split(" ")
        token_data = TokenData(username=username, scopes=token_scopes)
    except InvalidTokenError:
        raise UnauthorizedException(message="Could not validate credentials")
    user = user_repo.get_user_by_username(session=session, username=token_data.username)
    if len(security_scopes.scopes) > 0 and not any(
        scope in token_data.scopes for scope in security_scopes.scopes
    ):
        raise UnauthorizedException(message="Not enough permissions")
    return user
