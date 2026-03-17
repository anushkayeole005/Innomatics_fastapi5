from fastapi import FastAPI, Query
from pydantic import BaseModel
import math

app = FastAPI()

# ================== PRODUCTS ==================
products = [
    {"id": 1, "name": "Wireless Mouse", "price": 499, "category": "Electronics"},
    {"id": 2, "name": "Notebook", "price": 99, "category": "Stationery"},
    {"id": 3, "name": "USB Hub", "price": 799, "category": "Electronics"},
    {"id": 4, "name": "Pen Set", "price": 49, "category": "Stationery"}
]

# ================== SEARCH ==================
@app.get("/products/search")
def search_products(keyword: str = Query(...)):
    result = [p for p in products if keyword.lower() in p["name"].lower()]
    if not result:
        return {"message": "No products found"}
    return {"total_found": len(result), "products": result}

# ================== SORT ==================
@app.get("/products/sort")
def sort_products(sort_by: str = "price", order: str = "asc"):
    if sort_by not in ["price", "name"]:
        return {"error": "sort_by must be 'price' or 'name'"}

    reverse = True if order == "desc" else False
    sorted_data = sorted(products, key=lambda x: x[sort_by], reverse=reverse)

    return {"sort_by": sort_by, "order": order, "products": sorted_data}

# ================== SORT BY CATEGORY ==================
@app.get("/products/sort-by-category")
def sort_by_category():
    sorted_data = sorted(products, key=lambda x: (x["category"], x["price"]))
    return {"products": sorted_data}

# ================== PAGINATION ==================
@app.get("/products/page")
def paginate(page: int = 1, limit: int = 2):
    total = len(products)
    total_pages = math.ceil(total / limit)

    start = (page - 1) * limit
    end = start + limit

    return {
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
        "products": products[start:end]
    }

# ================== BROWSE ==================
@app.get("/products/browse")
def browse_products(
    keyword: str = Query(None),
    sort_by: str = Query("price"),
    order: str = Query("asc"),
    page: int = Query(1, ge=1),
    limit: int = Query(4, ge=1)
):
    filtered = products

    # Filter
    if keyword:
        filtered = [p for p in products if keyword.lower() in p["name"].lower()]

    # Sort
    if sort_by not in ["price", "name"]:
        return {"error": "sort_by must be 'price' or 'name'"}

    reverse = True if order == "desc" else False
    sorted_data = sorted(filtered, key=lambda x: x[sort_by], reverse=reverse)

    # Pagination
    total_found = len(sorted_data)
    total_pages = math.ceil(total_found / limit) if total_found > 0 else 1

    start = (page - 1) * limit
    end = start + limit

    return {
        "keyword": keyword,
        "sort_by": sort_by,
        "order": order,
        "page": page,
        "limit": limit,
        "total_found": total_found,
        "total_pages": total_pages,
        "products": sorted_data[start:end]
    }

# ================== ORDERS ==================
orders = []
order_id_counter = 1

class Order(BaseModel):
    customer_name: str
    product: str
    quantity: int

@app.post("/orders")
def create_order(order: Order):
    global order_id_counter
    new_order = {
        "order_id": order_id_counter,
        "customer_name": order.customer_name,
        "product": order.product,
        "quantity": order.quantity
    }
    orders.append(new_order)
    order_id_counter += 1
    return new_order

# ================== SEARCH ORDERS ==================
@app.get("/orders/search")
def search_orders(customer_name: str = Query(...)):
    result = [
        o for o in orders
        if customer_name.lower() in o["customer_name"].lower()
    ]

    if not result:
        return {"message": "No orders found for this customer"}

    return {
        "customer_name": customer_name,
        "total_found": len(result),
        "orders": result
    }

# ================== BONUS: ORDERS PAGINATION ==================
@app.get("/orders/page")
def paginate_orders(page: int = 1, limit: int = 3):
    total = len(orders)
    total_pages = math.ceil(total / limit) if total > 0 else 1

    start = (page - 1) * limit
    end = start + limit

    return {
        "page": page,
        "limit": limit,
        "total_orders": total,
        "total_pages": total_pages,
        "orders": orders[start:end]
    }