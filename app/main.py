import logging
import threading
from fastapi import FastAPI
from app.webhooks.router import router as webhook_router
from app.db.database import init_db
from app.queue.embedded_worker import start_worker

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="CodeReviewAI",
    description="AI-powered GitHub App for automated PR code reviews",
    version="1.0.0",
)

app.include_router(webhook_router, prefix="/webhooks")


@app.on_event("startup")
async def startup():
    logger.info("Starting CodeReviewAI...")
    init_db()
    # Start the Redis worker in a background thread
    thread = threading.Thread(target=start_worker, daemon=True)
    thread.start()
    logger.info("Background worker started.")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "CodeReviewAI"}