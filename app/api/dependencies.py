from fastapi import Depends, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlmodel import Session, select

from app.core.exceptions import ApiException
from app.core.security import decode_access_token
from app.db.session import get_db
from app.models.user import User, UserRole


http_bearer = HTTPBearer()

async def get_current_user(
        db: Session = Depends(get_db),
        token: HTTPAuthorizationCredentials = Depends(http_bearer)
) -> User:
    payload = decode_access_token(token.credentials)
    sub = payload.get("sub")

    if not sub:
        raise ApiException("Could not validate credentials", status.HTTP_401_UNAUTHORIZED)

    try:
        user_id = int(sub)
    except (TypeError, ValueError):
        raise ApiException("Could not validate credentials", status.HTTP_401_UNAUTHORIZED)

    statement = select(User).where(User.id == user_id)
    user = (await db.exec(statement)).first()

    if not user:
        raise ApiException("User not found.", status.HTTP_404_NOT_FOUND)
    if not user.active:
        raise ApiException("User is inactive", status.HTTP_400_BAD_REQUEST)

    return user

async def get_current_admin(
        current_user: User = Depends(get_current_user)
) -> User:
    if current_user.role != UserRole.ADMIN:
        raise ApiException("You do not have administrative privileges", status.HTTP_403_FORBIDDEN)

    return current_user

async def get_current_admin_or_delivery(
        current_user: User = Depends(get_current_user)
) -> User:
    if current_user.role not  in [UserRole.admin, UserRole.DELIVERY]:
        raise ApiException("You do not have administrative privileges to access this resource", status.HTTP_403_FORBIDDEN)

    return current_user