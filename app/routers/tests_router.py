from fastapi import APIRouter
import asyncio
import logging
from app.tests import run_all_tests_sync

logger = logging.getLogger(__name__)
router = APIRouter(tags=["tests"])

@router.get("/api/run-tests")
async def execute_tests():
    logger.info("Running automated tests...")
    results = await asyncio.to_thread(run_all_tests_sync)
    passed = sum(1 for r in results if r["status"] == "passed")
    failed = len(results) - passed
    return {
        "total": len(results),
        "passed": passed,
        "failed": failed,
        "details": results
    }