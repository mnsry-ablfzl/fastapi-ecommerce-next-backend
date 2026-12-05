from email.message import EmailMessage
from pathlib import Path

import aiosmtplib
from jinja2 import Environment, FileSystemLoader, select_autoescape

from app.core.config import settings

TEMPLATE_DIR = Path(__file__).resolve().parent.parent / "templates"
jinja_env = Environment(
    loader=FileSystemLoader(TEMPLATE_DIR),
    autoescape=select_autoescape(["html"]),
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