"""
Web scraping module for the Automated Price Drop Alert Tracker.
Fetches product pages and extracts product names and numeric prices.
"""

import logging
import re
from typing import Optional, Tuple
import requests
from bs4 import BeautifulSoup

# Configure logging
logger = logging.getLogger("price_scraper")
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s")
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)

# Standard browser request headers to avoid simple bot blockers
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/123.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;"
        "q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8"
    ),
    "Accept-Encoding": "gzip, deflate",
    "Connection": "keep-alive",
}

# Common price CSS selectors used by e-commerce templates
PRICE_SELECTORS = [
    "[itemprop='price']",
    ".price",
    "#price",
    ".current-price",
    ".product-price",
    ".sale-price",
    ".offer-price",
    ".pdp-price",
    ".a-price .a-offscreen",
    ".a-price-whole",
    "span.price",
    "div.price",
    "p.price",
]


def clean_price_string(price_str: str) -> Optional[float]:
    """
    Cleans a price string by removing currency symbols, labels, and commas,
    then converts it into a float.

    Examples:
        "₹1,499"     -> 1499.0
        "$1,499.99"  -> 1499.99
        "Rs. 2,500"  -> 2500.0
        "Price: €99" -> 99.0
    """
    if not price_str or not isinstance(price_str, str):
        return None

    # Step 1: Remove common currency symbols and prefixes using string methods
    cleaned = price_str.strip()
    currency_tokens = ["₹", "$", "€", "£", "¥", "Rs.", "Rs", "INR", "USD", "EUR", "Price:", ":"]
    for token in currency_tokens:
        cleaned = cleaned.replace(token, "")

    # Step 2: Remove commas used as thousands separators
    cleaned = cleaned.replace(",", "").strip()

    # Step 3: Extract the numeric pattern (integer or decimal)
    match = re.search(r"\d+(?:\.\d+)?", cleaned)
    if match:
        try:
            return float(match.group(0))
        except ValueError:
            return None

    return None


def extract_product_name(soup: BeautifulSoup) -> str:
    """
    Attempts to extract the product name from standard HTML elements.
    Falls back to 'Test Product' if no suitable name is detected.
    """
    # 1. Check Open Graph meta tag
    og_title = soup.find("meta", property="og:title")
    if og_title and og_title.get("content"):
        content = og_title["content"].strip()
        if content:
            return content

    # 2. Check <h1> tag (common for product detail pages)
    h1 = soup.find("h1")
    if h1 and h1.get_text(strip=True):
        return h1.get_text(strip=True)

    # 3. Check HTML <title> tag
    title_tag = soup.find("title")
    if title_tag and title_tag.get_text(strip=True):
        title_text = title_tag.get_text(strip=True)
        # Remove common site name suffixes like ' | StoreName' or ' - Site'
        cleaned_title = re.split(r"\s+[\-\|_]\s+", title_text)[0].strip()
        if cleaned_title:
            return cleaned_title
        return title_text

    # Default fallback
    return "Test Product"


def extract_price(soup: BeautifulSoup, page_text: str) -> Optional[float]:
    """
    Locates and cleans the product price from the BeautifulSoup parsed tree.
    Tries structured selectors first, then meta tags, then regex heuristics.
    """
    # 1. Check Schema.org & Open Graph price meta tags
    for attr_name, attr_val in [("itemprop", "price"), ("property", "product:price:amount"), ("property", "og:price:amount")]:
        meta_price = soup.find("meta", attrs={attr_name: attr_val})
        if meta_price and meta_price.get("content"):
            parsed = clean_price_string(meta_price["content"])
            if parsed is not None:
                return parsed

    # 2. Check common e-commerce CSS selectors
    for selector in PRICE_SELECTORS:
        el = soup.select_one(selector)
        if el:
            # Check content attribute if present, else visible text
            val = el.get("content") or el.get_text()
            parsed = clean_price_string(val)
            if parsed is not None:
                return parsed

    # 3. Heuristic fallback: search text for currency symbols followed by numbers
    currency_regex = re.compile(
        r"(?:₹|\$|€|£|Rs\.?)\s*([\d,]+(?:\.\d{1,2})?)",
        re.IGNORECASE
    )
    match = currency_regex.search(page_text)
    if match:
        parsed = clean_price_string(match.group(1))
        if parsed is not None:
            return parsed

    return None


def scrape_product(url: str, timeout: int = 10) -> Tuple[str, Optional[float]]:
    """
    Fetches a webpage and extracts the product name and current price.

    Args:
        url (str): The URL of the product page to scrape.
        timeout (int): Request timeout in seconds (default 10s).

    Returns:
        Tuple[str, Optional[float]]: A tuple containing (product_name, current_price).
        If the price cannot be scraped or the request fails, price will be None.
    """
    try:
        response = requests.get(
            url,
            headers=DEFAULT_HEADERS,
            timeout=timeout,
            allow_redirects=True
        )
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        product_name = extract_product_name(soup)
        current_price = extract_price(soup, response.text)

        logger.info(
            "Scraped '%s': Name='%s', Price=%s",
            url, product_name, current_price
        )
        return product_name, current_price

    except requests.RequestException as e:
        logger.warning("Network/HTTP error scraping '%s': %s", url, e)
        return "Test Product", None
    except Exception as e:
        logger.error("Unexpected error scraping '%s': %s", url, e)
        return "Test Product", None
