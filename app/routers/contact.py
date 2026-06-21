from fastapi import APIRouter, Request, HTTPException
from app.models.contact import ContactRequest, ContactResponse
from app.services.contact_service import process_contact
from app.utils.rate_limiter import limiter
import logging

logger = logging.getLogger(__name__)
router = APIRouter(tags=["contact"])

@router.post("/api/contact", response_model=ContactResponse, status_code=201)
@limiter.limit("5/hour")
async def submit_contact(request: Request, contact: ContactRequest):
    try:
        contact_id = await process_contact(contact.model_dump())
        return ContactResponse(
            message="Спасибо за обращение! Мы свяжемся с вами.",
            contact_id=contact_id
        )
    except Exception as e:
        logger.error(f"Error processing contact: {e}")
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")