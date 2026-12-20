"""
Database configuration and models for the Automated Price Drop Alert Tracker.
Uses SQLAlchemy ORM with a PostgreSQL database backend.
"""

import os
from dotenv import load_dotenv
from sqlalchemy import Boolean, Column, Float, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://postgres:postgres@localhost:5432/dropalert_db"
)

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class Alert(Base):
    """
    SQLAlchemy model representing a product price drop alert.

    Columns:
    - id: Unique identifier for each alert (Primary Key).
    - product_name: Name of the item being tracked.
    - product_url: URL to scrape for current price.
    - target_price: Threshold price to trigger the alert.
    - current_price: Most recently scraped price (nullable initially).
    - is_triggered: Status flag indicating whether the alert has fired.
    """
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String, nullable=False, default="Test Product")
    product_url = Column(String, nullable=False)
    target_price = Column(Float, nullable=False)
    current_price = Column(Float, nullable=True, default=None)
    is_triggered = Column(Boolean, nullable=False, default=False)

    def __repr__(self) -> str:
        return (
            f"<Alert(id={self.id}, product_name='{self.product_name}', "
            f"target_price={self.target_price}, current_price={self.current_price}, "
            f"is_triggered={self.is_triggered})>"
        )


def init_db() -> None:
    """Creates all database tables defined in metadata if they don't already exist."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """
    FastAPI dependency that provides a database session per request
    and guarantees it is closed when the request finishes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
