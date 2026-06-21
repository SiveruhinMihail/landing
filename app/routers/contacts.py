from fastapi import APIRouter, Query
from app.db import get_connection

router = APIRouter(tags=["contacts"])

@router.get("/api/contacts")
def get_contacts(limit: int = Query(10, ge=1, le=100)):
    conn = get_connection()
    cur = conn.execute(
        "SELECT id, name, email, comment, sentiment, reply, created_at FROM contacts ORDER BY id DESC LIMIT ?",
        (limit,)
    )
    contacts = [dict(row) for row in cur.fetchall()]
    conn.close()
    return {"contacts": contacts}