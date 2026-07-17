from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite file will be created automatically in the project folder
DATABASE_URL = "sqlite:///./spiro.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # needed for SQLite + FastAPI
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """
    Dependency injected into every route that needs DB access.
    Guarantees the session is always closed after the request.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Called once on startup — creates all tables if they don't exist yet.
    Safe to call multiple times (won't overwrite existing data).
    """
    from models import Base  # import here to avoid circular imports
    Base.metadata.create_all(bind=engine)
