import smtplib
from email.mime.text import MIMEText
from typing import Optional

from .config import settings


def send_email(subject: str, body: str, to_address: str) -> Optional[str]:
    """
    Envía un correo de texto plano. Devuelve None si todo va bien,
    o un string con el error si no se pudo enviar.
    """
    if not settings.smtp_host or not settings.smtp_from:
        return "SMTP no configurado (faltan SMTP_HOST/SMTP_FROM)"

    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = settings.smtp_from
    msg["To"] = to_address

    try:
        with smtplib.SMTP(settings.smtp_host, settings.smtp_port or 25, timeout=10) as server:
            server.starttls()
            if settings.smtp_user and settings.smtp_password:
                server.login(settings.smtp_user, settings.smtp_password)
            server.send_message(msg)
        return None
    except Exception as exc:  # noqa: BLE001
        return str(exc)
