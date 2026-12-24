from email.message import EmailMessage
from pathlib import Path

import aiosmtplib
from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.core.config import settings
from app.core.exceptions import ApiException
from app.models.order import Order

TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"
jinja_env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=select_autoescape(["html"]),
)


async def send_reset_password_email(email: str, name: str, code: str, reset_url: str):
    message = EmailMessage()
    message["Subject"] = "Password Reset Request - Action Required"
    message["From"] = settings.MAIL_FROM
    message["To"] = email

    # Plain-text fallback first, so every client has something to show
    message.set_content(
        f"Hello {name},\n\n"
        f"Your password reset code is: {code}\n"
        f"Or reset it here: {reset_url}\n\n"
        "If you didn't request this, you can ignore this email."
    )

    try:
        template = jinja_env.get_template("reset_password.html")
        html_content = template.render(name=name, code=code, reset_url=reset_url)
        message.add_alternative(html_content, subtype="html")
    except Exception as e:
        print(f"Template error: {e}")

    try:
        await aiosmtplib.send(
            message,
            hostname=settings.MAIL_HOST,
            port=int(settings.MAIL_PORT),
            username=settings.MAIL_USER,
            password=settings.MAIL_PASS,
        )
        print("Forgot Password email sent successfully!")
    except Exception as e:
        print(f"Error sending Forgot Password email: {e}")
        raise ApiException(
            message=f"Error sending email {e}",
            status_code=500
        )


async def send_welcome_email(email: str, name: str):
    message = EmailMessage()
    message["Subject"] = "Welcome To Mansoori Shop"
    message["From"] = settings.MAIL_FROM
    message["To"] = email

    # Plain-text fallback first, so every client has something to show
    message.set_content(f"Hello {name}, Welcome to Mansoori Shop")

    try:
        template = jinja_env.get_template("welcome.html")
        html_content = template.render(name=name, frontendUrl=settings.FRONTEND_URL)
        message.add_alternative(html_content, subtype="html")
    except Exception as e:
        print(f"Template error: {e}")

    try:
        await aiosmtplib.send(
            message,
            hostname=settings.MAIL_HOST,
            port=int(settings.MAIL_PORT),
            username=settings.MAIL_USER,
            password=settings.MAIL_PASS,
        )
        print("Welcome email sent successfully!")
    except Exception as e:
        print(f"Error sending welcome email: {e}")

async def send_order_status_update_email(
        email: str,
        name: str,
        order: Order
):
    try:
        template = jinja_env.get_template("order-status.html")

        html_content = template.render(
            name=name,
            order_id=order.id,
            status=order.status.value.upper(),
            address=order.total_price,
            items=order.items
        )

        message = EmailMessage()
        message["Subject"] = f"Update: Order #{order.id} is now {order.status.value}"
        message["From"] = settings.MAIL_FROM
        message["TO"] = email
        message.add_alternative(html_content, subtype="html")

        await aiosmtplib.send(
            message,
            hostname=settings.MAIL_HOST,
            port=int(settings.MAIL_PORT),
            username=settings.MAIL_USER,
            password=settings.MAIL_PASS,
            start_tls=True
        )

        print("ORDER status updated send successfully!")

    except Exception as e:
        print(f"❌ Email Error: {e}")


async def send_order_confirmation_email(
        email: str,
        name: str,
        order: Order
):
    template = jinja_env.get_template("order_confirmation.html")
    html_content = template.render(
        name=name,
        order_id=order.id,
        total=order.total_price,
        address=order.shipping_address,
    )

    message = EmailMessage()
    message["Subject"] = f"Confirmation: Order #{order.id}"
    message["From"] = settings.MAIL_FROM
    message["To"] = email
    message.add_alternative(html_content, subtype="html")

    try:
        await aiosmtplib.send(
            message,
            hostname=settings.MAIL_HOST,
            port=int(settings.MAIL_PORT),
            username=settings.MAIL_USER,
            password=settings.MAIL_PASS,
            start_tls=True,
        )
        print(f"✅ Order Confirmation email sent to {email}")
    except Exception as e:
        print(f"❌ SMTP Error for sending Order Confirmation email: {e}")


async def notify_delivery_team_of_order(
        order:Order,
        customer_name:str
):
    try:
        template = jinja_env.get_template("delivery_person_order_notification.html")

        html_content = template.render(
            customer_name=customer_name,
            order_id=order.id,
            order_status=order.status,
            payment_status=order.payment.status if order.payment else "Unknown",
            total=order.total_price,
            address=order.shipping_address,
            items=order.items,  # This allows the admin to see the product list
            order_date=order.created_at.strftime("%Y-%m-%d %H:%M"),
        )

        message = EmailMessage()
        message["Subject"] = f"🚨 New Order Received: #{order.id}"
        message["From"] = settings.MAIL_FROM
        message["To"] = settings.DELIVERY_PERSON_EMAIL  # Ensure this is in your delibery email
        message.add_alternative(html_content, subtype="html")

        await aiosmtplib.send(
            message,
            hostname=settings.MAIL_HOST,
            port=int(settings.MAIL_PORT),
            username=settings.MAIL_USER,
            password=settings.MAIL_PASS,
            start_tls=True,
        )
        print(f"✅ Delivery team notified of Order #{order.id}")
    except Exception as e:
        print(f"❌ Delivery Email Error to notify Delivery Man: {e}")


async def send_payment_notification(
    email: str,
    name: str,
    order_id: int,
    status: str,
    amount: str = None,
    error: str = None,  
):
    template_name = (
        "payment-success.html" if status == "success" else "payment-failed.html"
    )
    subject = (
        f"Payment Successful - Order #{order_id}"
        if status == "success"
        else f"Payment Failed - Order #{order_id}"
    )


    try:
        template = jinja_env.get_template(template_name)
        html_content = template.render(
            name=name,
            order_id=order_id,
            amount=amount,
            currency="USD",
            error_message=error,
        )

        message = EmailMessage()
        message["Subject"] = subject
        message["From"] = settings.MAIL_FROM
        message["To"] = email
        message.add_alternative(html_content, subtype="html")

        await aiosmtplib.send(
            message,
            hostname=settings.MAIL_HOST,
            port=int(settings.MAIL_PORT),
            username=settings.MAIL_USER,
            password=settings.MAIL_PASS,
            start_tls=True,
        )
        print("success sending payment email out")
        
    except Exception as e:
        print(f"❌ Email error: {e}")
    