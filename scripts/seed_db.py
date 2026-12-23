import asyncio
import os
import random
import sys
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
if not Path(".env").exists() and (PROJECT_ROOT / ".env").exists():
    os.chdir(PROJECT_ROOT)

from pwdlib import PasswordHash
from sqlmodel import select

from app.db.session import async_session, engine
from app.models.cart import Cart, CartItem
from app.models.category import Category
from app.models.notification import Notification, NotificationType
from app.models.order import Order, OrderStatus
from app.models.order_item import OrderItem
from app.models.payment import Payment, PaymentStatus
from app.models.product import Product
from app.models.reset_code import ResetCode
from app.models.review import Review
from app.models.user import User, UserRole

password_hasher = PasswordHash.recommended()
DEFAULT_PASSWORD = "Password123!"


USERS_DATA = [
    {
        "email": "admin@mansoorishop.com",
        "name": "Ali Mansoori",
        "role": UserRole.ADMIN,
        "address": "100 Commerce Blvd, Suite 400, Austin, TX 78701",
        "profile_picture": "uploads/profiles/6fef_hosna.png",
    },
    {
        "email": "delivery@mansoorishop.com",
        "name": "Reza Courier",
        "role": UserRole.DELIVERY,
        "address": "250 Logistics Way, Austin, TX 78702",
        "profile_picture": None,
    },
    {
        "email": "sara.ahmadi@example.com",
        "name": "Sara Ahmadi",
        "role": UserRole.CUSTOMER,
        "address": "42 Maple Street, Apt 3B, Seattle, WA 98101",
        "profile_picture": None,
    },
    {
        "email": "daniel.kim@example.com",
        "name": "Daniel Kim",
        "role": UserRole.CUSTOMER,
        "address": "785 Oakridge Ave, San Jose, CA 95112",
        "profile_picture": None,
    },
    {
        "email": "mina.karimi@example.com",
        "name": "Mina Karimi",
        "role": UserRole.CUSTOMER,
        "address": "19 Pinecrest Lane, Denver, CO 80203",
        "profile_picture": None,
    },
    {
        "email": "lucas.miller@example.com",
        "name": "Lucas Miller",
        "role": UserRole.CUSTOMER,
        "address": "512 Cedar Drive, Chicago, IL 60611",
        "profile_picture": None,
    },
    {
        "email": "nina.patel@example.com",
        "name": "Nina Patel",
        "role": UserRole.CUSTOMER,
        "address": "880 Peachtree Rd, Atlanta, GA 30308",
        "profile_picture": None,
    },
]

CATEGORIES_DATA = [
    {
        "name": "Electronics",
        "description": "Smartphones, headphones, accessories, and everyday tech essentials.",
    },
    {
        "name": "Fashion & Apparel",
        "description": "Modern casual wear, outerwear, footwear, and seasonal essentials.",
    },
    {
        "name": "Home & Kitchen",
        "description": "Cookware, coffee gear, smart lighting, and minimalist home decor.",
    },
    {
        "name": "Books & Stationery",
        "description": "Bestselling technology and design books, notebooks, and desk supplies.",
    },
    {
        "name": "Sports & Outdoors",
        "description": "Fitness accessories, hydration bottles, yoga gear, and travel packs.",
    },
    {
        "name": "Beauty & Personal Care",
        "description": "Skincare essentials, grooming kits, and natural daily care products.",
    },
]

PRODUCTS_DATA = [
    {
        "category": "Electronics",
        "name": "Wireless Noise-Canceling Headphones",
        "description": "Over-ear Bluetooth 5.3 headphones with active noise cancellation and 35-hour battery life.",
        "price": Decimal("189.99"),
        "stock_quantity": 34,
        "image_url": "https://picsum.photos/seed/headphones/600/600",
    },
    {
        "category": "Electronics",
        "name": "Mechanical Compact Keyboard 75%",
        "description": "Hot-swappable aluminum mechanical keyboard with tactile switches and USB-C connectivity.",
        "price": Decimal("119.50"),
        "stock_quantity": 22,
        "image_url": "https://picsum.photos/seed/keyboard/600/600",
    },
    {
        "category": "Electronics",
        "name": "65W GaN Fast USB-C Charger",
        "description": "Dual-port compact GaN wall charger compatible with laptops, tablets, and smartphones.",
        "price": Decimal("39.99"),
        "stock_quantity": 75,
        "image_url": "https://picsum.photos/seed/charger/600/600",
    },
    {
        "category": "Fashion & Apparel",
        "name": "Heavyweight Organic Cotton Hoodie",
        "description": "Relaxed-fit 420gsm organic cotton fleece hoodie with reinforced seams.",
        "price": Decimal("68.00"),
        "stock_quantity": 45,
        "image_url": "https://picsum.photos/seed/hoodie/600/600",
    },
    {
        "category": "Fashion & Apparel",
        "name": "Minimalist Leather Sneakers",
        "description": "Full-grain leather low-top sneakers with cushioned OrthoLite insole.",
        "price": Decimal("129.00"),
        "stock_quantity": 18,
        "image_url": "https://picsum.photos/seed/sneakers/600/600",
    },
    {
        "category": "Fashion & Apparel",
        "name": "Classic Merino Wool Scarf",
        "description": "Soft, breathable 100% merino wool scarf woven for all-day warmth.",
        "price": Decimal("44.50"),
        "stock_quantity": 40,
        "image_url": "https://picsum.photos/seed/scarf/600/600",
    },
    {
        "category": "Home & Kitchen",
        "name": "Precision Gooseneck Electric Kettle",
        "description": "Variable temperature stainless steel kettle ideal for pour-over coffee and loose-leaf tea.",
        "price": Decimal("84.99"),
        "stock_quantity": 27,
        "image_url": "https://picsum.photos/seed/kettle/600/600",
    },
    {
        "category": "Home & Kitchen",
        "name": "Cast Iron Dutch Oven 5.5 Qt",
        "description": "Enameled cast iron pot built for slow-simmered stews, braises, and artisan bread.",
        "price": Decimal("149.00"),
        "stock_quantity": 15,
        "image_url": "https://picsum.photos/seed/dutchoven/600/600",
    },
    {
        "category": "Home & Kitchen",
        "name": "Warm LED Ambient Desk Lamp",
        "description": "Touch-dimmable matte aluminum desk lamp with three color temperature presets.",
        "price": Decimal("54.00"),
        "stock_quantity": 50,
        "image_url": "https://picsum.photos/seed/desklamp/600/600",
    },
    {
        "category": "Books & Stationery",
        "name": "Designing Data-Intensive Systems",
        "description": "Comprehensive hardcover guide to scalable, reliable, and maintainable software architectures.",
        "price": Decimal("49.95"),
        "stock_quantity": 32,
        "image_url": "https://picsum.photos/seed/techbook/600/600",
    },
    {
        "category": "Books & Stationery",
        "name": "Dotted Hardcover Notebook A5",
        "description": "192-page 120gsm fountain-pen friendly dotted journal with lay-flat binding.",
        "price": Decimal("18.50"),
        "stock_quantity": 90,
        "image_url": "https://picsum.photos/seed/notebook/600/600",
    },
    {
        "category": "Books & Stationery",
        "name": "Machined Brass Rollerball Pen",
        "description": "Balanced solid brass pen that develops a unique patina over years of daily writing.",
        "price": Decimal("36.00"),
        "stock_quantity": 42,
        "image_url": "https://picsum.photos/seed/brasspen/600/600",
    },
    {
        "category": "Sports & Outdoors",
        "name": "Insulated Stainless Water Bottle 32oz",
        "description": "Double-wall vacuum insulated bottle that keeps drinks cold for 24 hours.",
        "price": Decimal("32.00"),
        "stock_quantity": 64,
        "image_url": "https://picsum.photos/seed/waterbottle/600/600",
    },
    {
        "category": "Sports & Outdoors",
        "name": "Non-Slip Natural Cork Yoga Mat",
        "description": "Eco-friendly high-density cork and natural rubber mat for studio or home practice.",
        "price": Decimal("74.00"),
        "stock_quantity": 25,
        "image_url": "https://picsum.photos/seed/yogamat/600/600",
    },
    {
        "category": "Sports & Outdoors",
        "name": "Weatherproof Daypack 24L",
        "description": "Ripstop nylon commuter and trail backpack with padded 16-inch laptop sleeve.",
        "price": Decimal("98.00"),
        "stock_quantity": 29,
        "image_url": "https://picsum.photos/seed/daypack/600/600",
    },
    {
        "category": "Beauty & Personal Care",
        "name": "Hydrating Hyaluronic Facial Serum",
        "description": "Lightweight fragrance-free daily hydration serum with vitamin B5 and multi-weight hyaluronic acid.",
        "price": Decimal("28.00"),
        "stock_quantity": 55,
        "image_url": "https://picsum.photos/seed/serum/600/600",
    },
    {
        "category": "Beauty & Personal Care",
        "name": "Cedarwood & Bergamot Hand Wash",
        "description": "Gentle botanical liquid hand soap enriched with aloe vera and essential oils.",
        "price": Decimal("22.00"),
        "stock_quantity": 60,
        "image_url": "https://picsum.photos/seed/handwash/600/600",
    },
    {
        "category": "Beauty & Personal Care",
        "name": "Travel Grooming & Skincare Kit",
        "description": "TSA-friendly four-piece cleanser, moisturizer, lip balm, and canvas dopp pouch.",
        "price": Decimal("46.00"),
        "stock_quantity": 30,
        "image_url": "https://picsum.photos/seed/groomingkit/600/600",
    },
]

REVIEW_COMMENTS = [
    (5, "Exceeded my expectations! Build quality and packaging were both top-notch."),
    (5, "Works flawlessly out of the box. Would definitely buy again."),
    (4, "Very solid product for the price. Delivery was quick as well."),
    (4, "Great everyday quality, subtle design, and reliable performance."),
    (5, "One of the best purchases I have made this year. Highly recommended!"),
    (3, "Good overall, though shipping took an extra day compared to estimate."),
]

async def seed_database() -> None:
    rng = random.Random(42)
    now_naive = datetime.now(timezone.utc).replace(tzinfo=None)
    now_utc = datetime.now(timezone.utc)

    async with async_session() as session:
        # 1. Users
        hashed_pw = password_hasher.hash(DEFAULT_PASSWORD)
        users_by_email: dict[str, User] = {}
        existing_users = (await session.exec(select(User))).all()
        for u in existing_users:
            users_by_email[u.email] = u

        created_users = 0
        for u_data in USERS_DATA:
            if u_data["email"] not in users_by_email:
                user = User(
                    email=u_data["email"],
                    name=u_data["name"],
                    hashed_password=hashed_pw,
                    role=u_data["role"],
                    address=u_data["address"],
                    profile_picture=u_data["profile_picture"],
                    active=True,
                )
                session.add(user)
                users_by_email[user.email] = user
                created_users += 1

        await session.flush()

        # 2. Categories
        categories_by_name: dict[str, Category] = {}
        existing_categories = (await session.exec(select(Category))).all()
        for c in existing_categories:
            categories_by_name[c.name] = c

        created_categories = 0
        for c_data in CATEGORIES_DATA:
            if c_data["name"] not in categories_by_name:
                cat = Category(name=c_data["name"], description=c_data["description"])
                session.add(cat)
                categories_by_name[cat.name] = cat
                created_categories += 1

        await session.flush()

        # 3. Products
        existing_products = (await session.exec(select(Product))).all()
        products_by_name: dict[str, Product] = {p.name: p for p in existing_products}

        created_products = 0
        for idx, p_data in enumerate(PRODUCTS_DATA):
            if p_data["name"] not in products_by_name:
                category = categories_by_name[p_data["category"]]
                product = Product(
                    name=p_data["name"],
                    description=p_data["description"],
                    price=p_data["price"],
                    stock_quantity=p_data["stock_quantity"],
                    image_url=p_data["image_url"],
                    category_id=category.id,
                    created_at=now_naive - timedelta(days=30 - idx),
                )
                session.add(product)
                products_by_name[product.name] = product
                created_products += 1

        await session.flush()

        all_users = list(users_by_email.values())
        customers = [u for u in all_users if u.role == UserRole.CUSTOMER]
        if not customers:
            customers = all_users
        all_products = list(products_by_name.values())

        # 4. Carts & CartItems
        existing_carts = (await session.exec(select(Cart))).all()
        carts_by_user_id = {cart.user_id: cart for cart in existing_carts}
        created_carts = 0
        created_cart_items = 0

        for customer in customers[:4]:
            if customer.id not in carts_by_user_id:
                cart = Cart(user_id=customer.id)
                session.add(cart)
                await session.flush()
                carts_by_user_id[customer.id] = cart
                created_carts += 1

                chosen_products = rng.sample(all_products, k=min(2, len(all_products)))
                for prod in chosen_products:
                    cart_item = CartItem(
                        cart_id=cart.id,
                        product_id=prod.id,
                        quantity=rng.randint(1, 2),
                    )
                    session.add(cart_item)
                    created_cart_items += 1

        # 5. Orders, OrderItems, Payments & Reviews (seed only if orders table is empty)
        existing_orders = (await session.exec(select(Order))).all()
        created_orders = 0
        created_order_items = 0
        created_payments = 0
        created_reviews = 0

        if not existing_orders and customers and all_products:
            order_specs = [
                (customers[0], OrderStatus.DELIVERED, PaymentStatus.COMPLETED, "card", 18),
                (customers[1 % len(customers)], OrderStatus.DELIVERED, PaymentStatus.COMPLETED, "stripe", 12),
                (customers[2 % len(customers)], OrderStatus.SHIPPED, PaymentStatus.COMPLETED, "card", 6),
                (customers[3 % len(customers)], OrderStatus.PROCESSING, PaymentStatus.COMPLETED, "bank_transfer", 3),
                (customers[4 % len(customers)], OrderStatus.PENDING, PaymentStatus.PENDING, "card", 1),
                (customers[0], OrderStatus.CANCELLED, PaymentStatus.REFUNDED, "card", 9),
                (customers[1 % len(customers)], OrderStatus.DELIVERED, PaymentStatus.COMPLETED, "card", 22),
            ]

            for idx, (customer, order_status, payment_status, pay_method, days_ago) in enumerate(order_specs, start=1):
                chosen_products = rng.sample(all_products, k=min(rng.randint(2, 3), len(all_products)))
                total_price = Decimal("0.00")
                order_created_at = now_naive - timedelta(days=days_ago, hours=idx)

                order = Order(
                    user_id=customer.id,
                    total_price=Decimal("0.00"),
                    status=order_status,
                    shipping_address=customer.address or "123 Default Street, Austin, TX 78701",
                    created_at=order_created_at,
                )
                session.add(order)
                await session.flush()
                created_orders += 1

                for prod in chosen_products:
                    qty = rng.randint(1, 3)
                    unit_price = prod.price
                    total_price += unit_price * qty
                    is_delivered = order_status == OrderStatus.DELIVERED

                    order_item = OrderItem(
                        order_id=order.id,
                        product_id=prod.id,
                        quantity=qty,
                        unit_price=unit_price,
                        is_reviewed=is_delivered,
                    )
                    session.add(order_item)
                    created_order_items += 1

                    if is_delivered:
                        rating, comment = rng.choice(REVIEW_COMMENTS)
                        review = Review(
                            rating=rating,
                            comment=comment,
                            username=customer.name,
                            product_id=prod.id,
                            user_id=customer.id,
                            created_at=order_created_at + timedelta(days=2),
                        )
                        session.add(review)
                        created_reviews += 1

                order.total_price = total_price
                session.add(order)

                payment = Payment(
                    amount=total_price,
                    currency="usd",
                    status=payment_status,
                    provider_transaction_id=f"txn_seed_{order.id:04d}_{rng.randint(100000, 999999)}",
                    payment_method=pay_method,
                    order_id=order.id,
                    created_at=order_created_at + timedelta(minutes=5),
                )
                session.add(payment)
                created_payments += 1

        # 6. Notifications (seed if empty)
        existing_notifications = (await session.exec(select(Notification))).all()
        created_notifications = 0
        if not existing_notifications and customers:
            sample_notifications = [
                (
                    customers[0].email,
                    "Welcome to Mansoori Shop!",
                    f"Hi {customers[0].name}, thanks for creating your account with us.",
                    NotificationType.WELCOME,
                    20,
                ),
                (
                    customers[0].email,
                    "Order Delivered",
                    "Your recent order has been delivered. Enjoy your items and leave a review!",
                    NotificationType.ORDER_UPDATE,
                    15,
                ),
                (
                    customers[1 % len(customers)].email,
                    "Payment Confirmed",
                    "Your payment was processed successfully via Stripe.",
                    NotificationType.PAYMENT_UPDATE,
                    11,
                ),
                (
                    customers[2 % len(customers)].email,
                    "Weekend Electronics Sale",
                    "Save up to 20% on headphones and mechanical keyboards this week.",
                    NotificationType.PROMOTIONAL,
                    5,
                ),
                (
                    customers[3 % len(customers)].email,
                    "Security Alert: New Sign-In",
                    "A new sign-in was detected on your account. Contact support if this wasn't you.",
                    NotificationType.SECURITY,
                    2,
                ),
            ]
            for email, title, message, notif_type, days_ago in sample_notifications:
                session.add(
                    Notification(
                        recipient_email=email,
                        title=title,
                        message=message,
                        notification_type=notif_type,
                        created_at=now_naive - timedelta(days=days_ago),
                    )
                )
                created_notifications += 1

        # 7. ResetCodes (seed if empty)
        existing_codes = (await session.exec(select(ResetCode))).all()
        created_reset_codes = 0
        if not existing_codes and customers:
            sample_codes = [
                ResetCode(
                    email=customers[0].email,
                    code="SEED01",
                    created_at=now_utc,
                    expires_at=now_utc + timedelta(hours=5),
                ),
                ResetCode(
                    email=customers[1 % len(customers)].email,
                    code="SEED02",
                    created_at=now_utc - timedelta(hours=6),
                    expires_at=now_utc - timedelta(hours=1),
                ),
            ]
            for rc in sample_codes:
                session.add(rc)
                created_reset_codes += 1

        await session.commit()

    print("Database seeding completed successfully!")
    print(f"  users added:         {created_users}")
    print(f"  categories added:    {created_categories}")
    print(f"  products added:      {created_products}")
    print(f"  carts added:         {created_carts}")
    print(f"  cart_items added:    {created_cart_items}")
    print(f"  orders added:        {created_orders}")
    print(f"  order_items added:   {created_order_items}")
    print(f"  payments added:      {created_payments}")
    print(f"  reviews added:       {created_reviews}")
    print(f"  notifications added: {created_notifications}")
    print(f"  reset_codes added:   {created_reset_codes}")
    print(f"\nDefault password for seeded users: {DEFAULT_PASSWORD}")


async def main() -> None:
    try:
        await seed_database()
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())


