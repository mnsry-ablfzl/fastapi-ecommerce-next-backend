from fastapi import APIRouter
from .auth import router as auth_router
from .user import router as users_router
from .category import router as category_router
from .product import router as product_router
from .cart import router as cart_router
from .review import router as review_router
from .report import router as report_router
from .payment import router as payment_router



api_router = APIRouter(
    prefix="/api"
)


@api_router.get("/health")
async def health_check():
    return {
            "message": "API is working..."
            }

@api_router.get("/hello")
async def say_hello():
    return "hello"


api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(category_router)
api_router.include_router(product_router)
api_router.include_router(cart_router)
api_router.include_router(review_router)
api_router.include_router(report_router)
api_router.include_router(payment_router)