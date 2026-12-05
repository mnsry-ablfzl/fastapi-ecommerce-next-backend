from unittest import result
from argon2 import hash_password
from fastapi import status
from pwdlib import PasswordHash
from sqlmodel import Session, select


from app.core.exceptions import ApiException
from app.core.security import create_access_token
from app.models.user import User
from app.schemas.user import TokenData, UserCreate, UserLogin
from app.services.email import send_welcome_email


password_hasher = PasswordHash.recommended()

async def register_new_user(db: Session, user_data: UserCreate):
    statement = select(User).where(User.email == user_data.email)
    result = await db.exec(statement)
    if result.first():
        raise ApiException(
            message="User with this email already exists.",
            status_code=status.HTTP_400_BAD_REQUEST
        )

    hashed_password = password_hasher.hash(user_data.password)

    db_user = User(
        email=user_data.email,
        name=user_data.name,
        hashed_password=hashed_password,
        role=user_data.role
    )

    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)

    await send_welcome_email(db_user.email, db_user.name)

    return db_user


async def login_user(db: Session, login_data: UserLogin):
    statement = select(User).where(User.email == login_data.email)
    result = await db.exec(statement)
    user = result.first()

    if not user or not password_hasher.verify(login_data.password, user.hashed_password):
        raise ApiException(
            message="Invalid email or password",
            status_code=status.HTTP_401_UNAUTHORIZED
        )

    token = create_access_token(data={"sub": str(user.id), "role": user.role})

    return TokenData(token=token, user=user)