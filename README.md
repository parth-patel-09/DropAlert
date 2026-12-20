# 🚀 DropAlert – Automated Price Drop Alert Tracker

DropAlert is a Python-based backend application that monitors e-commerce product prices, detects price drops against user-defined target prices, stores tracking information in PostgreSQL, and generates automated console alerts.

## 🛠️ Tech Stack

- **Backend:** FastAPI
- **Database:** PostgreSQL
- **ORM:** SQLAlchemy
- **Database Driver:** Psycopg 3
- **Web Scraping:** Requests, BeautifulSoup4
- **Validation:** Pydantic
- **Configuration:** Python-dotenv

## 📁 Project Structure

```text
automated_price_drop_project/
│
├── database.py
├── scraper.py
├── main.py
├── worker.py
├── mock_store.py
├── test_suite.py
├── requirements.txt
├── .env
├── .gitignore
├── run_all.bat
├── run_all.ps1
└── README.md
```

## ⚙️ Features

- Track product prices using product URLs.
- Set custom target prices for products.
- Scrape product names and prices automatically.
- Store tracking information in PostgreSQL.
- Monitor prices using a background worker.
- Generate console alerts when prices drop.
- REST API endpoints to create and view price trackers.
- Local mock store for testing without external websites.

## 🐘 PostgreSQL Setup

1. Install [PostgreSQL](https://www.postgresql.org/download/).
2. Create a database:

```sql
CREATE DATABASE dropalert_db;
```

3. Create a `.env` file in the project directory:

```env
DATABASE_URL=postgresql+psycopg://postgres:your_password@localhost:5432/dropalert_db
WORKER_INTERVAL=3600
```

Replace `your_password` with your PostgreSQL password.

## 📦 Installation

Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd automated_price_drop_project
```

Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## ▶️ Running the Application

Run FastAPI in Terminal 1:

```bash
uvicorn main:app --reload --port 8000
```

Run the background worker in Terminal 2:

```bash
python worker.py
```

API documentation:

http://127.0.0.1:8000/docs

**Alternative:** Run `run_all.bat` to start both services in separate terminals on Windows.

## 🔗 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/alerts` | Create a product price tracker |
| GET | `/alerts` | View active trackers |
| GET | `/alerts?active_only=false` | View all trackers |

**Example POST Request:**

```json
{
  "product_url": "https://example.com/product/1",
  "target_price": 1499.00
}
```

## 🧪 Testing

Run the automated test suite:

```bash
python test_suite.py
```

For offline testing, start the mock store:

```bash
uvicorn mock_store:app --port 8001
```

Example product page:

http://127.0.0.1:8001/product/keyboard

To simulate a price drop:

```bash
curl -X POST "http://127.0.0.1:8001/product/keyboard/set-price?new_price=1399"
```

## 🔮 Future Improvements

- Email and notification alerts.
- Support for multiple e-commerce platforms.
- Improved scraping and error handling.
- Alembic database migrations.
- Cloud deployment.

---

**DropAlert – Track Prices. Detect Drops. Never Miss a Deal! 🚀**
