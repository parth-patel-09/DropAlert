# 🚀 DropAlert – Automated Price Drop Alert Tracker

DropAlert is a full-stack application that monitors e-commerce product prices, detects price drops against user-defined target prices, stores tracking information in PostgreSQL, and provides a separate web dashboard alongside automated console alerts.

## 🛠️ Tech Stack

- **Backend:** FastAPI
- **Frontend:** HTML, CSS, JavaScript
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
├── backend/
│   ├── database.py
│   ├── scraper.py
│   ├── main.py
│   ├── worker.py
│   ├── test_suite.py
│   ├── requirements.txt
│   └── .env
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── .gitignore
└── README.md
```

## ⚙️ Features

- Track product prices using external product URLs.
- Set custom target prices for products.
- Scrape product names and prices automatically from external websites.
- Store tracking information in PostgreSQL.
- Monitor prices using a background worker.
- Generate console alerts when prices drop.
- REST API endpoints to create and view price trackers.

## 🐘 PostgreSQL Setup

1. Install [PostgreSQL](https://www.postgresql.org/download/).
2. Create a database:

```sql
CREATE DATABASE dropalert_db;
```

3. Create a `.env` file inside `backend/`:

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
pip install -r backend/requirements.txt
```

## ▶️ Running the Application

Run FastAPI in Terminal 1:

```bash
cd backend
uvicorn main:app --reload --port 8000
```

Run the background worker in Terminal 2:

```bash
cd backend
python worker.py
```

Run the separate frontend in Terminal 3:

```bash
python -m http.server 3000 --directory frontend
```

- Frontend UI: http://127.0.0.1:3000
- API documentation: http://127.0.0.1:8000/docs

## 🔗 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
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

Run the automated test suite (requires `httpx` for FastAPI's `TestClient`):

```bash
pip install httpx
cd backend
python test_suite.py
```

To test against a live external website, create an alert with a real product URL:

```bash
curl -X POST "http://127.0.0.1:8000/alerts" -H "Content-Type: application/json" -d "{\"product_url\": \"https://example.com/product/1\", \"target_price\": 1499.00}"
```

Then run `python worker.py` to scrape and check prices from the external site.

## 🔮 Future Improvements

- Email and notification alerts.
- Support for multiple e-commerce platforms.
- Improved scraping and error handling.
- Alembic database migrations.
- Cloud deployment.

---

**DropAlert – Track Prices. Detect Drops. Never Miss a Deal! 🚀**
