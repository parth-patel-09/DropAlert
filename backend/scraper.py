"""
Web scraping module for the Automated Price Drop Alert Tracker.
Uses the Apify Amazon Product Scraper actor (BG3WDrGdteHgZgbPK) to fetch
product details and numeric prices from Amazon product URLs.
"""

import logging
import os
import re
from typing import Any, Optional, Tuple
from urllib.parse import urlparse

from apify_client import ApifyClient
from dotenv import load_dotenv

load_dotenv()

# Configure logging
logger = logging.getLogger("price_scraper")
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

APIFY_ACTOR_ID = "BG3WDrGdteHgZgbPK"


def is_amazon_url(url: str) -> bool:
    """Returns True if the given URL belongs to an Amazon domain."""
    try:
        hostname = (urlparse(url).hostname or "").lower()
        return hostname == "amazon.com" or hostname.endswith(".amazon.com") or "amazon." in hostname
    except Exception:
        return False


def clean_price_string(price_val: Any) -> Optional[float]:
    """
    Cleans a price value (float, int, dict, or string) into a float.

    Examples:
        1499.0                -> 1499.0
        {"value": 1499.99}    -> 1499.99
        "₹1,499"              -> 1499.0
        "$1,499.99"           -> 1499.99
    """
    if price_val is None:
        return None

    if isinstance(price_val, (int, float)):
        return float(price_val)

    if isinstance(price_val, dict):
        if "value" in price_val and price_val["value"] is not None:
            return clean_price_string(price_val["value"])
        return None

    if not isinstance(price_val, str):
        return None

    cleaned = price_val.strip()
    currency_tokens = ["₹", "$", "€", "£", "¥", "Rs.", "Rs", "INR", "USD", "EUR", "Price:", ":"]
    for token in currency_tokens:
        cleaned = cleaned.replace(token, "")

    cleaned = cleaned.replace(",", "").strip()
    match = re.search(r"\d+(?:\.\d+)?", cleaned)
    if match:
        try:
            return float(match.group(0))
        except ValueError:
            return None

    return None


def scrape_product(url: str, timeout: int = 120) -> Tuple[str, Optional[float]]:
    """
    Scrapes an Amazon product page using the Apify Amazon Product Scraper actor
    and extracts the product name and current price.

    Args:
        url (str): The Amazon product URL to scrape.
        timeout (int): Actor run timeout in seconds (default 120s).

    Returns:
        Tuple[str, Optional[float]]: (product_name, current_price).
        If the API token is missing, URL is not Amazon, or scraping fails,
        price will be None.
    """
    if not is_amazon_url(url):
        logger.warning("Rejected non-Amazon URL: '%s'", url)
        return "Amazon Product", None

    api_token = os.getenv("APIFY_API_TOKEN", "").strip()
    if not api_token:
        logger.error("APIFY_API_TOKEN is not set in environment/.env. Cannot scrape '%s'.", url)
        return "Amazon Product", None

    try:
        client = ApifyClient(api_token)
        run_input = {
            "categoryOrProductUrls": [{"url": url}],
            "maxItemsPerStartUrl": 1,
        }

        logger.info("Running Apify Amazon Product Scraper (%s) for '%s'", APIFY_ACTOR_ID, url)
        run = client.actor(APIFY_ACTOR_ID).call(run_input=run_input, timeout_secs=timeout)

        dataset_id = run.get("defaultDatasetId") if run else None
        if not dataset_id:
            logger.warning("Apify actor returned no dataset for '%s'", url)
            return "Amazon Product", None

        items = list(client.dataset(dataset_id).iterate_items())
        if not items:
            logger.warning("Apify dataset is empty for '%s'", url)
            return "Amazon Product", None

        item = items[0]
        product_name = (
            item.get("title")
            or item.get("name")
            or item.get("productTitle")
            or "Amazon Product"
        ).strip()

        raw_price = (
            item.get("price")
            or item.get("currentPrice")
            or item.get("offerPrice")
        )
        current_price = clean_price_string(raw_price)

        logger.info(
            "Scraped Amazon product '%s': Name='%s', Price=%s",
            url, product_name, current_price
        )
        return product_name, current_price

    except Exception as e:
        logger.error("Apify scraping error for '%s': %s", url, e)
        return "Amazon Product", None
