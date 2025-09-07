import smtplib, ssl
from email.message import EmailMessage
from app.core.config import settings

def send_reset_email(to_email: str, reset_link: str) -> None:
    if not (settings.SMTP_HOST and settings.SMTP_FROM):
        return  # 未設定就略過（但 API 仍回 ok）
    msg = EmailMessage()
    msg["Subject"] = "Reset your password"
    msg["From"] = settings.SMTP_FROM
    msg["To"] = to_email
    plain = f"Click the link to reset your password:\n{reset_link}\n\nIf you didn't request this, ignore this email."
    html = f"""<p>Click the link to reset your password:</p>
               <p><a href="{reset_link}">{reset_link}</a></p>
               <p>If you didn't request this, just ignore this email.</p>"""
    msg.set_content(plain)
    msg.add_alternative(html, subtype="html")

    if settings.SMTP_PORT == 465:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(settings.SMTP_HOST, settings.SMTP_PORT, context=context) as s:
            if settings.SMTP_USER and settings.SMTP_PASSWORD:
                s.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            s.send_message(msg)
    else:
        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as s:
            if settings.SMTP_TLS:
                s.starttls(context=ssl.create_default_context())
            if settings.SMTP_USER and settings.SMTP_PASSWORD:
                s.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            s.send_message(msg)
