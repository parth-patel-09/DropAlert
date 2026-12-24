"""
FastAPI application for the Automated Price Drop Alert Tracker.
Exposes RESTful endpoints to register new price trackers and list active trackers.
"""

import os
import sys
from contextlib import asynccontextmanager
from typing import List, Optional
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy.orm import Session

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from database import Alert, get_db, init_db
from scraper import is_amazon_url, scrape_product


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan event handler that ensures database tables are created
    when the FastAPI application starts up.
    """
    init_db()
    yield


app = FastAPI(
    title="Automated Price Drop Alert Tracker API",
    description="A lightweight backend to track e-commerce product prices and receive drop alerts.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --- Pydantic Schemas ---

class AlertCreate(BaseModel):
    """Payload schema for creating a new price tracker alert."""
    product_url: str = Field(
        ...,
        description="The web link of the product to scrape",
        examples=["https://example.com/item/1001"]
    )
    target_price: float = Field(
        ...,
        gt=0,
        description="The target threshold price that triggers an alert",
        examples=[1499.00]
    )


class AlertResponse(BaseModel):
    """Response schema for an alert tracker record."""
    id: int
    product_name: str
    product_url: str
    target_price: float
    current_price: Optional[float] = None
    is_triggered: bool

    class Config:
        from_attributes = True


# --- API Endpoints ---

@app.get("/", tags=["Health"])
def root():
    """Root status endpoint."""
    return {
        "status": "healthy",
        "service": "Automated Price Drop Alert Tracker",
        "documentation": "/docs"
    }


@app.post(
    "/alerts",
    response_model=AlertResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new price drop alert tracker",
    tags=["Alerts"]
)
def create_alert(payload: AlertCreate, db: Session = Depends(get_db)):
    """
    Accepts a JSON payload containing `product_url` and `target_price`.
    Performs an initial scrape to fetch the product name and current price,
    saves the tracker to the database, and returns the created record.
    """
    url_str = str(payload.product_url).strip()
    if not url_str.startswith("http://") and not url_str.startswith("https://"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="product_url must start with http:// or https://"
        )

    if not is_amazon_url(url_str):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only Amazon product URLs are supported right now."
        )

    # Perform initial scrape to populate product name and current price
    scraped_name, scraped_price = scrape_product(url_str)

    # Initialize new Alert record
    new_alert = Alert(
        product_name=scraped_name or "Amazon Product",
        product_url=url_str,
        target_price=payload.target_price,
        current_price=scraped_price,
        is_triggered=False
    )

    db.add(new_alert)
    db.commit()
    db.refresh(new_alert)

    return new_alert


@app.get(
    "/alerts",
    response_model=List[AlertResponse],
    summary="List all active price trackers",
    tags=["Alerts"]
)
def get_alerts(active_only: bool = True, db: Session = Depends(get_db)):
    """
    Returns a list of all active trackers in the database (where `is_triggered` is False)
    so you can monitor what is currently being tracked.
    
    Query parameters:
    - active_only (bool): If True (default), returns only active (untriggered) alerts.
                          If False, returns all alerts including triggered ones.
    """
    query = db.query(Alert)
    if active_only:
        query = query.filter(Alert.is_triggered == False)
    
    alerts = query.order_by(Alert.id.desc()).all()
    return alerts
