"""
Test suite for the Automated Price Drop Alert Tracker.
Verifies database schema, scraper extraction and cleaning,
FastAPI endpoints, and worker trigger logic.
"""

import os
import unittest
from unittest.mock import patch, MagicMock
from bs4 import BeautifulSoup
from fastapi.testclient import TestClient

from database import Alert, Base, SessionLocal, engine, init_db
from scraper import clean_price_string, extract_price, extract_product_name, scrape_product
from main import app
import worker


class TestPriceTracker(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Create tables
        Base.metadata.create_all(bind=engine)
        cls.client = TestClient(app)

    def setUp(self):
        # Clean up database table between tests
        db = SessionLocal()
        try:
            db.query(Alert).delete()
            db.commit()
        finally:
            db.close()

    # --- Step 1: Database Schema Tests ---
    def test_database_schema(self):
        db = SessionLocal()
        try:
            alert = Alert(
                product_name="Sony WH-1000XM5",
                product_url="https://example.com/headphones",
                target_price=24999.00,
                current_price=29999.00,
                is_triggered=False
            )
            db.add(alert)
            db.commit()
            db.refresh(alert)

            self.assertIsNotNone(alert.id)
            self.assertEqual(alert.product_name, "Sony WH-1000XM5")
            self.assertEqual(alert.target_price, 24999.00)
            self.assertEqual(alert.current_price, 29999.00)
            self.assertFalse(alert.is_triggered)
        finally:
            db.close()

    # --- Step 2: Scraper Price Cleaning & Extraction Tests ---
    def test_clean_price_string(self):
        test_cases = [
            ("₹1,499", 1499.0),
            ("$1,499.99", 1499.99),
            ("Rs. 2,500.00", 2500.0),
            ("€99.95", 99.95),
            ("£750", 750.0),
            ("1499", 1499.0),
            ("Price: $49.50", 49.50),
            ("Invalid String", None),
            ("", None),
        ]
        for raw, expected in test_cases:
            cleaned = clean_price_string(raw)
            self.assertEqual(
                cleaned, expected,
                f"Failed cleaning '{raw}': expected {expected}, got {cleaned}"
            )

    def test_extract_product_name_and_price_from_html(self):
        html_content = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Gaming Mechanical Keyboard - TechStore</title>
            <meta property="og:title" content="Wireless RGB Mechanical Keyboard" />
            <meta itemprop="price" content="3,999.00" />
        </head>
        <body>
            <h1>Wireless RGB Mechanical Keyboard</h1>
            <div class="product-price">₹3,999.00</div>
        </body>
        </html>
        """
        soup = BeautifulSoup(html_content, "html.parser")
        name = extract_product_name(soup)
        price = extract_price(soup, html_content)

        self.assertEqual(name, "Wireless RGB Mechanical Keyboard")
        self.assertEqual(price, 3999.00)

    @patch("scraper.requests.get")
    def test_scrape_product_mocked(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.text = """
        <html>
            <head><title>Ergonomic Mouse</title></head>
            <body>
                <h1>Ergonomic Wireless Mouse</h1>
                <span class="price">$59.99</span>
            </body>
        </html>
        """
        mock_get.return_value = mock_response

        name, price = scrape_product("https://example.com/mouse")
        self.assertEqual(name, "Ergonomic Wireless Mouse")
        self.assertEqual(price, 59.99)

    # --- Step 3: FastAPI Endpoint Tests ---
    @patch("main.scrape_product")
    def test_api_create_and_get_alerts(self, mock_scrape):
        mock_scrape.return_value = ("Logitech MX Master 3S", 8499.00)

        # 1. Test POST /alerts
        payload = {
            "product_url": "https://example.com/item/101",
            "target_price": 7999.00
        }
        post_response = self.client.post("/alerts", json=payload)
        self.assertEqual(post_response.status_code, 201)
        data = post_response.json()
        self.assertIn("id", data)
        self.assertEqual(data["product_name"], "Logitech MX Master 3S")
        self.assertEqual(data["target_price"], 7999.00)
        self.assertEqual(data["current_price"], 8499.00)
        self.assertFalse(data["is_triggered"])

        # 2. Test GET /alerts
        get_response = self.client.get("/alerts")
        self.assertEqual(get_response.status_code, 200)
        alerts_list = get_response.json()
        self.assertEqual(len(alerts_list), 1)
        self.assertEqual(alerts_list[0]["id"], data["id"])

    # --- Step 4: Worker Cycle Logic Tests ---
    @patch("worker.scrape_product")
    def test_worker_price_drop_triggers_alert(self, mock_scrape):
        db = SessionLocal()
        try:
            # Alert with target 1500, initial price 2000
            alert = Alert(
                product_name="Smart Fitness Watch",
                product_url="https://example.com/watch",
                target_price=1500.00,
                current_price=2000.00,
                is_triggered=False
            )
            db.add(alert)
            db.commit()
            db.refresh(alert)
            alert_id = alert.id
        finally:
            db.close()

        # Mock scraper returning a dropped price: 1400.00 (<= 1500.00)
        mock_scrape.return_value = ("Smart Fitness Watch", 1400.00)

        # Run one worker cycle
        worker.run_price_check_cycle()

        # Check DB to verify is_triggered is True and current_price updated
        db = SessionLocal()
        try:
            updated_alert = db.query(Alert).filter(Alert.id == alert_id).first()
            self.assertIsNotNone(updated_alert)
            self.assertEqual(updated_alert.current_price, 1400.00)
            self.assertTrue(updated_alert.is_triggered)
        finally:
            db.close()


if __name__ == "__main__":
    unittest.main()
