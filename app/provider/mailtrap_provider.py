import os
import smtplib
from email.message import EmailMessage


def send_smtp_email(to_email: str, subject: str, body: str) -> None:
    host = os.getenv("MAILTRAP_HOST", "sandbox.smtp.mailtrap.io").strip()
    port = int(os.getenv("MAILTRAP_PORT", "587").strip())
    username = os.getenv("MAILTRAP_USERNAME", "").strip()
    password = os.getenv("MAILTRAP_PASSWORD", "").strip()
    sender = os.getenv("MAIL_FROM", "no-reply@alumni.local").strip()

    if not username or not password:
        raise ValueError("MAILTRAP_USERNAME ve MAILTRAP_PASSWORD tanımlanmalıdır.")

    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = to_email
    msg["Subject"] = subject
    msg.set_content(body)

    if port == 465:
        with smtplib.SMTP_SSL(host, port, timeout=15) as server:
            server.login(username, password)
            server.send_message(msg)
    else:
        with smtplib.SMTP(host, port, timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(username, password)
            server.send_message(msg)