from fastapi import APIRouter, Depends, status
from sqlmodel import Session

from app.schemas.response import ApiResponse
from app.schemas.user import UserCreate, UserRead
from app.db.session import get_db
from app.services.user import register_new_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate, db: Session = Depends(get_db)
) -> ApiResponse[UserRead]:
    user = await register_new_user(db, user_data)
    return ApiResponse[UserRead](
        status=status.HTTP_201_CREATED,
        message="User Registered Successfully!",
        data=user
    )