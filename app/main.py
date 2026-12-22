from pathlib import Path
from typing import List
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI(title="QA Fullstack E-Commerce Lab API", version="1.0.0")

STATIC_DIR = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# In-memory product catalog (deterministic for E2E & CI testing)
PRODUCTS = [
    {"id": 1, "name": "Wireless Mechanical Keyboard", "price": 129000, "stock": 10, "category": "Gear"},
    {"id": 2, "name": "Ergonomic Vertical Mouse", "price": 59000, "stock": 15, "category": "Gear"},
    {"id": 3, "name": "27-inch QHD Monitor", "price": 349000, "stock": 5, "category": "Display"},
    {"id": 4, "name": "USB-C Multiport Hub", "price": 45000, "stock": 20, "category": "Accessory"},
]

ORDERS: List[dict] = []


class CartItem(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, description="주문 수량은 1 이상이어야 합니다.")


class CheckoutRequest(BaseModel):
    customer_name: str = Field(min_length=2)
    customer_email: str = Field(min_length=5)
    items: List[CartItem]


@app.get("/")
def serve_index():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
def health_check():
    return {"status": "ok", "products_count": len(PRODUCTS), "orders_count": len(ORDERS)}


@app.get("/api/products")
def list_products():
    return {"items": PRODUCTS}


@app.post("/api/checkout")
def checkout(payload: CheckoutRequest):
    if not payload.items:
        raise HTTPException(status_code=400, detail="장바구니가 비어 있습니다.")

    product_map = {p["id"]: p for p in PRODUCTS}
    total_amount = 0
    order_lines = []

    for item in payload.items:
        product = product_map.get(item.product_id)
        if not product:
            raise HTTPException(status_code=404, detail=f"존재하지 않는 상품입니다: ID {item.product_id}")
        if item.quantity > product["stock"]:
            raise HTTPException(
                status_code=400,
                detail=f"{product['name']}의 재고가 부족합니다. (남은 재고: {product['stock']})",
            )
        line_total = product["price"] * item.quantity
        total_amount += line_total
        order_lines.append(
            {
                "product_id": product["id"],
                "name": product["name"],
                "quantity": item.quantity,
                "unit_price": product["price"],
                "line_total": line_total,
            }
        )

    order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
    order = {
        "order_id": order_id,
        "customer_name": payload.customer_name,
        "customer_email": payload.customer_email,
        "items": order_lines,
        "total_amount": total_amount,
        "status": "CONFIRMED",
    }
    ORDERS.append(order)
    return order


@app.get("/api/orders")
def list_orders():
    return {"orders": ORDERS}
