import logging
from app.db import get_connection
from app.services.ai_service import AiService
from app.services.email_service import EmailService

logger = logging.getLogger(__name__)

ai_service = AiService()
email_service = EmailService()

async def process_contact(contact_data: dict) -> int:
  
    conn = get_connection()
    cur = conn.execute(
        "INSERT INTO contacts (name, phone, email, comment) VALUES (?, ?, ?, ?)",
        (contact_data["name"], contact_data["phone"], contact_data["email"], contact_data["comment"])
    )
    contact_id = cur.lastrowid
    if contact_id is None:
        conn.close()
        raise RuntimeError("Failed to insert contact")
    
    conn.commit()

    sentiment = ai_service.analyze_sentiment(contact_data["comment"])
    reply = ai_service.generate_reply(contact_data["name"], contact_data["comment"])

    conn.execute(
        "UPDATE contacts SET sentiment=?, reply=? WHERE id=?",
        (sentiment, reply, contact_id)
    )
    conn.commit()
    conn.close()

    contact_full = {**contact_data, "id": contact_id, "sentiment": sentiment, "reply": reply}
    await email_service.send_owner_notification(contact_full)
    await email_service.send_user_reply(contact_full, reply)

    return contact_id