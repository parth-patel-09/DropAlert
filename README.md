# Automated Price Drop Alert Tracker 🚀

A production-grade, clean, and modular backend system that monitors e-commerce product pages, detects price drops against user-defined target thresholds, updates a SQLite database, and prints automated alerts.

---

## 🏗️ Architecture & Project Structure

The project is structured into logical, decoupled components:

```text
automated_price_drop_project/
│
├── database.py         # Step 1: SQLite connection & SQLAlchemy ORM Alert model
├── scraper.py          # Step 2: Web scraper using requests & BeautifulSoup
├── main.py             # Step 3: FastAPI REST API (POST /alerts & GET /alerts)
├── worker.py           # Step 4: Background automation worker loop (hourly poll)
│
├── requirements.txt    # Project dependencies
├── test_suite.py       # Comprehensive unit & integration tests
├── mock_store.py       # (Optional) Local e-commerce store for offline testing
├── run_all.bat         # Windows Command Prompt batch runner
├── run_all.ps1         # Windows PowerShell runner
└── README.md           # Documentation and guide
```

---

## ⚙️ Tech Stack Choices

- **Web Framework:** [FastAPI](https://fastapi.tiangolo.com/) + [Uvicorn](https://www.uvicorn.org/)
- **Database ORM:** [SQLAlchemy](https://www.sqlalchemy.org/) with [SQLite](https://www.sqlite.org/)
- **Scraping:** [Requests](https://requests.readthedocs.io/) and [BeautifulSoup4](https://www.crummy.com/software/BeautifulSoup/)
- **Validation:** [Pydantic v2](https://docs.pydantic.dev/)

---

## 📋 Detailed Step-by-Step Implementation

### Step 1: Database Schema (`database.py`)
Defines the `alerts` table in SQLite with the required columns:
- `id` (Integer, Primary Key) - Unique identifier for each alert tracker.
- `product_name` (String) - Name of the tracked product (defaults to "Test Product" if not found).
- `product_url` (String) - Target webpage URL to scrape.
- `target_price` (Float) - Price threshold that triggers the alert.
- `current_price` (Float, Nullable) - Latest scraped price.
- `is_triggered` (Boolean) - `False` by default; flips to `True` once a drop is detected.

Also provides `init_db()` to automatically create tables and `get_db()` as a FastAPI dependency.

### Step 2: The Core Scraper (`scraper.py`)
- Standard browser headers (`User-Agent`, `Accept-Language`, etc.) to prevent basic blocking.
- `clean_price_string(price_str)`: Uses Python string methods and regex to strip currency symbols (`₹`, `$`, `€`, `£`, `Rs.`), commas (thousands separators), and whitespace, returning a clean `float`.
- Extracts product name via OpenGraph `<meta property="og:title">`, `<h1>`, or `<title>`, falling back to `"Test Product"`.
- Checks common e-commerce CSS selectors (`[itemprop='price']`, `.price`, `#price`, `.current-price`, etc.).
- Returns `(product_name: str, current_price: Optional[float])`.

### Step 3: The API Endpoints (`main.py`)
FastAPI application with two primary endpoints:
1. `POST /alerts`:
   - Payload: `{"product_url": "https://...", "target_price": 1499.00}`
   - Performs an initial scrape to fetch product name and current price.
   - Saves record into database and returns HTTP 201 with the created object.
2. `GET /alerts`:
   - Returns a list of active trackers (`is_triggered == False`).
   - Supports query parameter `?active_only=false` to view full history including triggered alerts.

Interactive Swagger UI is automatically available at: `http://127.0.0.1:8000/docs`

### Step 4: The Automation Loop (`worker.py`)
- Continuous background loop running `while True:`.
- Includes a `time.sleep(3600)` delay at the end of each iteration (checks every hour).
- Queries all database records where `is_triggered == False`.
- Runs `scrape_product(alert.product_url)` on each active item.
- Condition check:
  - If `current_price <= target_price`:
    - Prints exactly: `[ALERT] Price dropped for Product X!` to the console.
    - Updates `is_triggered = True` in the database.
  - If not dropped:
    - Updates `current_price` in the database with the latest scraped price.

---

## 🚀 Setup & Installation

### 1. Install Dependencies
Open your terminal in the project directory:
```bash
pip install -r requirements.txt
```

---

## 🏃 Running the API and Worker Simultaneously

Because the API and the background worker need to operate concurrently, you can run them simultaneously using either of the following approaches:

### Option A: Using One-Click Runner Scripts (Recommended on Windows)

Double-click `run_all.bat` or run in PowerShell:
```powershell
.\run_all.ps1
```
This automatically opens two separate terminal windows—one for FastAPI and one for the Background Worker.

---

### Option B: Running in Two Separate Terminals

#### Terminal 1 — Start FastAPI Server:
```bash
uvicorn main:app --reload --port 8000
```
- Server URL: `http://127.0.0.1:8000`
- Interactive API Docs: `http://127.0.0.1:8000/docs`

#### Terminal 2 — Start Background Worker:
```bash
python worker.py
```
> **Tip for rapid testing:** You can override the 1-hour sleep delay for testing by setting the environment variable `WORKER_INTERVAL` (e.g. `set WORKER_INTERVAL=5` or `$env:WORKER_INTERVAL=5`).

---

## 🧪 Testing the API & Price Drop Automation

### 1. Create a New Tracker Alert (`POST /alerts`)

**Using cURL:**
```bash
curl -X POST "http://127.0.0.1:8000/alerts" \
     -H "Content-Type: application/json" \
     -d '{"product_url": "https://example.com/product/1", "target_price": 1499.00}'
```

**Response (HTTP 201):**
```json
{
  "id": 1,
  "product_name": "Test Product",
  "product_url": "https://example.com/product/1",
  "target_price": 1499.0,
  "current_price": 1899.0,
  "is_triggered": false
}
```

---

### 2. View Active Trackers (`GET /alerts`)

**Using cURL:**
```bash
curl -X GET "http://127.0.0.1:8000/alerts"
```

**Response (HTTP 200):**
```json
[
  {
    "id": 1,
    "product_name": "Test Product",
    "product_url": "https://example.com/product/1",
    "target_price": 1499.0,
    "current_price": 1899.0,
    "is_triggered": false
  }
]
```

---

### 3. Live Price Drop Demonstration (Mock Store)

To test a price drop without hitting third-party anti-scraping walls:

1. In a terminal, run the mock store:
   ```bash
   uvicorn mock_store:app --port 8001
   ```
   (Page will be live at `http://127.0.0.1:8001/product/keyboard` with price ₹1,999.00)

2. Create an alert for target price ₹1,500.00:
   ```bash
   curl -X POST "http://127.0.0.1:8000/alerts" \
        -H "Content-Type: application/json" \
        -d '{"product_url": "http://127.0.0.1:8001/product/keyboard", "target_price": 1500.00}'
   ```

3. Simulate a price drop to ₹1,399.00:
   ```bash
   curl -X POST "http://127.0.0.1:8001/product/keyboard/set-price?new_price=1399"
   ```

4. When the worker polls, it will output:
   ```text
   Checking ID 1: 'Mechanical RGB Gaming Keyboard' at http://127.0.0.1:8001/product/keyboard...
     -> Scraped Price: 1399.0 | Target Price: 1500.0
   [ALERT] Price dropped for Mechanical RGB Gaming Keyboard!
   ```

---

## 🔬 Running Automated Unit & Integration Tests

The test suite validates the database model, price parser regex/cleaning, API endpoints, and worker state transitions:

```bash
python test_suite.py
```
Output:
```text
Ran 6 tests in 0.505s

OK
```
