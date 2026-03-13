"""
Система управления продажами пищевых продуктов.
FastAPI приложение с CRUD операциями для товаров и заказов.
"""

from datetime import datetime
from enum import Enum
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Food Sales Management System",
    description="Система управления продажами пищевых продуктов",
    version="1.0.0",
)


# --- Enums ---

class ProductCategory(str, Enum):
    DAIRY = "dairy"
    MEAT = "meat"
    BAKERY = "bakery"
    BEVERAGES = "beverages"
    FROZEN = "frozen"
    PRODUCE = "produce"


class OrderStatus(str, Enum):
    CREATED = "created"
    CONFIRMED = "confirmed"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


# --- Schemas ---

class ProductCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    category: ProductCategory
    price: float = Field(..., gt=0)
    stock: int = Field(..., ge=0)
    expiry_date: Optional[str] = None


class Product(ProductCreate):
    id: int
    created_at: str


class OrderItem(BaseModel):
    product_id: int
    quantity: int = Field(..., gt=0)


class OrderCreate(BaseModel):
    customer_name: str = Field(..., min_length=1, max_length=200)
    items: list[OrderItem] = Field(..., min_length=1)


class Order(BaseModel):
    id: int
    customer_name: str
    items: list[OrderItem]
    total: float
    status: OrderStatus
    created_at: str


# --- In-memory storage ---

products_db: dict[int, dict] = {}
orders_db: dict[int, dict] = {}
_product_counter = 0
_order_counter = 0


def _reset_db():
    """Сброс БД — используется в тестах."""
    global products_db, orders_db, _product_counter, _order_counter
    products_db.clear()
    orders_db.clear()
    _product_counter = 0
    _order_counter = 0


# --- Product endpoints ---

@app.post("/products", response_model=Product, status_code=201)
def create_product(payload: ProductCreate):
    global _product_counter
    _product_counter += 1
    product = {
        "id": _product_counter,
        **payload.model_dump(),
        "created_at": datetime.utcnow().isoformat(),
    }
    products_db[_product_counter] = product
    return product


@app.get("/products", response_model=list[Product])
def list_products(
    category: Optional[ProductCategory] = None,
    in_stock: Optional[bool] = None,
):
    items = list(products_db.values())
    if category:
        items = [p for p in items if p["category"] == category]
    if in_stock is not None:
        items = [p for p in items if (p["stock"] > 0) == in_stock]
    return items


@app.get("/products/{product_id}", response_model=Product)
def get_product(product_id: int):
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    return products_db[product_id]


@app.patch("/products/{product_id}", response_model=Product)
def update_product(product_id: int, payload: ProductCreate):
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    products_db[product_id].update(payload.model_dump())
    return products_db[product_id]


@app.delete("/products/{product_id}", status_code=204)
def delete_product(product_id: int):
    if product_id not in products_db:
        raise HTTPException(status_code=404, detail="Product not found")
    del products_db[product_id]


# --- Order endpoints ---

@app.post("/orders", response_model=Order, status_code=201)
def create_order(payload: OrderCreate):
    global _order_counter
    total = 0.0
    for item in payload.items:
        if item.product_id not in products_db:
            raise HTTPException(
                status_code=404,
                detail=f"Product {item.product_id} not found",
            )
        product = products_db[item.product_id]
        if product["stock"] < item.quantity:
            raise HTTPException(
                status_code=400,
                detail=f"Insufficient stock for product {item.product_id}",
            )
        total += product["price"] * item.quantity

    # Списание остатков
    for item in payload.items:
        products_db[item.product_id]["stock"] -= item.quantity

    _order_counter += 1
    order = {
        "id": _order_counter,
        "customer_name": payload.customer_name,
        "items": [i.model_dump() for i in payload.items],
        "total": round(total, 2),
        "status": OrderStatus.CREATED,
        "created_at": datetime.utcnow().isoformat(),
    }
    orders_db[_order_counter] = order
    return order


@app.get("/orders", response_model=list[Order])
def list_orders(status: Optional[OrderStatus] = None):
    items = list(orders_db.values())
    if status:
        items = [o for o in items if o["status"] == status]
    return items


@app.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: int):
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    return orders_db[order_id]


@app.patch("/orders/{order_id}/status", response_model=Order)
def update_order_status(order_id: int, status: OrderStatus):
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    orders_db[order_id]["status"] = status
    return orders_db[order_id]


# --- Health ---

@app.get("/health")
def health():
    return {"status": "ok", "version": app.version}
