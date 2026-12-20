"""
Optional mock e-commerce server for local testing of price drops.
Run with: uvicorn mock_store:app --port 8001
"""

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI(title="Mock Local E-Commerce Store")

# Mutable in-memory price for testing price drop detection
store_state = {
    "price": 1999.00,
    "product_name": "Mechanical RGB Gaming Keyboard"
}


@app.get("/product/keyboard", response_class=HTMLResponse)
def get_product_page():
    """Renders a mock product detail page."""
    price = store_state["price"]
    name = store_state["product_name"]
    return f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>{name} - LocalStore</title>
        <meta property="og:title" content="{name}">
        <meta itemprop="price" content="{price:.2f}">
    </head>
    <body>
        <div class="container">
            <h1>{name}</h1>
            <p class="description">Premium mechanical keyboard with customizable RGB backlighting.</p>
            <div class="product-price">₹{price:,.2f}</div>
        </div>
    </body>
    </html>
    """


@app.post("/product/keyboard/set-price")
def set_product_price(new_price: float):
    """Utility endpoint to simulate a sudden price drop or change."""
    store_state["price"] = new_price
    return {
        "message": f"Updated price to ₹{new_price:,.2f}",
        "product_name": store_state["product_name"],
        "current_price": new_price
    }
