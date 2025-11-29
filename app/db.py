import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from .config import get_settings

logger = logging.getLogger(__name__)

settings = get_settings()

logger.info("Initializing database engine")
engine = create_engine(settings.database_url)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    from sqlalchemy.orm import Session

    logger.debug("Opening new DB session")
    db: Session = SessionLocal()
    try:
        yield db
    except Exception as exc:
        logger.exception("Error during DB session: %s", exc)
        raise
    finally:
        logger.debug("Closing DB session")
        db.close()
logger.info("Database engine initialized")