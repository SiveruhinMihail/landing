from fastapi import APIRouter
from app.db import get_connection
import logging

logger = logging.getLogger(__name__)
router = APIRouter(tags=["metrics"])

@router.get("/api/metrics")
def get_metrics():
    conn = get_connection()
    cur = conn.execute("SELECT COUNT(*) FROM contacts")
    total = cur.fetchone()[0]

    cur = conn.execute("SELECT COUNT(*) FROM contacts WHERE DATE(created_at) = DATE('now')")
    today = cur.fetchone()[0]

    cur = conn.execute("SELECT sentiment, COUNT(*) FROM contacts GROUP BY sentiment")
    rows = cur.fetchall()
    sentiment_distribution = {row[0] or "unknown": row[1] for row in rows}

    conn.close()

    return {
        "total_contacts": total,
        "today_contacts": today,
        "sentiment_distribution": sentiment_distribution
    }