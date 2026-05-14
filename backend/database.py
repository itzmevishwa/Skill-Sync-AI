"""
Initializes the SQLite database and provides a session dependency for FastAPI.
"""
from pathlib import Path
from sqlmodel import SQLModel, Session, create_engine

# Database file lives in the data/ folder
DB_DIR = Path(__file__).resolve().parent.parent / "data"
DB_DIR.mkdir(exist_ok=True)
DB_PATH = DB_DIR / "skill_sync.db"

DATABASE_URL = f"sqlite:///{DB_PATH}"

# echo=False keeps console clean; flip to True if you want to see SQL queries
engine = create_engine(DATABASE_URL, echo=False, connect_args={"check_same_thread": False})


def init_db() -> None:
    """Create all tables. Called once on app startup."""
    # Import schemas so SQLModel registers the tables
    from backend import schemas  # noqa: F401
    SQLModel.metadata.create_all(engine)


def get_session():
    """Yields a database session — FastAPI uses this as a dependency."""
    with Session(engine) as session:
        yield session