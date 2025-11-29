import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .db import Base, engine      
from .config import get_settings     
from .routers import conversations, users


# ---- Logging configuration (global) ----
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)
logger.info("Starting BOT GPT Backend application")

settings = get_settings()

# Create DB tables
logger.info("Creating database tables (if not exist)")
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # lock down for prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    logger.debug("Health check endpoint called")
    return {"status": "ok"}


app.include_router(users.router)
app.include_router(conversations.router)

logger.info("Application setup complete")
logger.info("BOT GPT Backend application is running")






