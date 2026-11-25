import smtplib
import ssl
from email.message import EmailMessage

from config import settings

def send_verification_email(recipient_email: str, verification_url: str) -> None:
    message = EmailMessage()

    message["From"] = settings.smtp_username
    message["To"] = recipient_email
    message["Subject"] = "SCSU Marketplace Verification Email"

    message.set_content(f"Click this link to verify your account: {verification_url}")

    context = ssl.create_default_context()

    with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=10) as server:
        server.starttls(context=context)
        server.login(settings.smtp_username, settings.smtp_password)
        server.send_message(message)
