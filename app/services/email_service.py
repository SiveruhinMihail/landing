import logging
import aiosmtplib
from email.message import EmailMessage
from app.config import settings

logger = logging.getLogger(__name__)

class EmailService:
    async def _send_email(self, to: str, subject: str, body: str):
        msg = EmailMessage()
        msg["From"] = settings.smtp_from
        msg["To"] = to
        msg["Subject"] = subject
        msg.set_content(body)

        try:
            await aiosmtplib.send(
                msg,
                hostname=settings.smtp_host,
                port=settings.smtp_port,
                username=settings.smtp_user or None,
                password=settings.smtp_password or None,
                use_tls=False,  
            )
            logger.info(f"Email sent to {to}")
        except Exception as e:
            logger.error(f"Failed to send email to {to}: {e}")

    async def send_owner_notification(self, contact: dict):
        subject = f"Новое обращение от {contact['name']}"
        body = (
            f"Имя: {contact['name']}\n"
            f"Телефон: {contact['phone']}\n"
            f"Email: {contact['email']}\n"
            f"Комментарий: {contact['comment']}\n"
        )
        await self._send_email(settings.owner_email, subject, body)

    async def send_user_reply(self, contact: dict, reply_text: str):
        subject = "Ваше обращение получено"
        body = (
            f"Уважаемый(ая) {contact['name']},\n\n"
            f"Вы писали:\n{contact['comment']}\n\n"
            f"Наш ответ:\n{reply_text}\n\n"
            "С уважением, команда поддержки."
        )
        await self._send_email(contact["email"], subject, body)