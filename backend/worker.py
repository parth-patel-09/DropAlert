"""
Background automation worker for the Automated Price Drop Alert Tracker.
Continuously polls active alert trackers, scrapes the latest product prices,
updates the PostgreSQL database, and prints notifications when prices drop.
"""

import os
import sys
import time
from datetime import datetime

from database import Alert, SessionLocal, init_db
from scraper import scrape_product

# Default polling interval: 3600 seconds (1 hour) as specified in requirements.
# Can be overridden via WORKER_INTERVAL environment variable (e.g. for quick testing).
CHECK_INTERVAL_SECONDS = int(os.getenv("WORKER_INTERVAL", 3600))


def run_price_check_cycle() -> None:
    """
    Executes one complete polling cycle:
    1. Queries the database for all active (untriggered) alerts.
    2. Runs the web scraper on each product URL.
    3. If current_price <= target_price:
       - Prints: "[ALERT] Price dropped for Product X!"
       - Updates is_triggered to True.
    4. If not dropped, updates current_price to the latest scraped value.
    """
    db = SessionLocal()
    try:
        active_alerts = db.query(Alert).filter(Alert.is_triggered == False).all()
        total_active = len(active_alerts)
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        print(f"\n[{timestamp}] Starting price check cycle. Active trackers: {total_active}")

        if total_active == 0:
            print("No active alerts to monitor at this time.")
            return

        for alert in active_alerts:
            print(f"Checking ID {alert.id}: '{alert.product_name}' at {alert.product_url}...")
            
            try:
                scraped_name, scraped_price = scrape_product(alert.product_url)
                
                # Update product name if scraper found a better name
                if scraped_name and (alert.product_name == "Test Product" or not alert.product_name):
                    alert.product_name = scraped_name

                if scraped_price is None:
                    print(f"  -> Warning: Could not extract price for '{alert.product_name}'. Retrying next cycle.")
                    continue

                print(f"  -> Scraped Price: {scraped_price} | Target Price: {alert.target_price}")

                # Check if price condition is met
                if scraped_price <= alert.target_price:
                    alert.current_price = scraped_price
                    alert.is_triggered = True
                    db.commit()
                    # Required notification format:
                    print(f"[ALERT] Price dropped for {alert.product_name}!")
                else:
                    # Update latest price in database
                    alert.current_price = scraped_price
                    db.commit()
                    print(f"  -> Price has not dropped yet. Database updated with latest price.")

            except Exception as e:
                db.rollback()
                print(f"  -> Error tracking alert ID {alert.id}: {e}")

        print(f"[{timestamp}] Price check cycle completed.\n")

    finally:
        db.close()


def main():
    """Main worker loop running indefinitely every hour."""
    print("=" * 65)
    print("  AUTOMATED PRICE DROP ALERT TRACKER - BACKGROUND WORKER")
    print(f"  Polling interval: {CHECK_INTERVAL_SECONDS} seconds ({CHECK_INTERVAL_SECONDS / 3600:.2f} hours)")
    print("=" * 65)

    # Ensure database schema is ready before starting the worker
    init_db()

    try:
        while True:
            run_price_check_cycle()
            print(f"Sleeping for {CHECK_INTERVAL_SECONDS} seconds before next check...\n")
            time.sleep(CHECK_INTERVAL_SECONDS)  # 3600 seconds delay
    except KeyboardInterrupt:
        print("\nWorker stopped by user (KeyboardInterrupt). Exiting cleanly.")
        sys.exit(0)


if __name__ == "__main__":
    main()
