from itertools import count
from typing import Optional, Literal

from fastapi import FastAPI, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

app = FastAPI(
    title="NaijaChop Food Ordering API",
    description="In-memory food ordering API. Data is stored only in Python lists and dictionaries.",
    version="1.0.0",
)

# In-memory storage only: no database is used.
meals: list[dict] = []
orders: list[dict] = []
meal_ids = count(1)
order_ids = count(1)

OrderStatus = Literal["pending", "processing", "completed", "cancelled"]
PaymentMethod = Literal["cash", "bank transfer", "card", "online"]

class MealCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=1, max_length=500)
    price: float = Field(gt=0)
    category: str = Field(min_length=1, max_length=50)
    is_available: bool = True

    @field_validator("name", "description", "category")
    @classmethod
    def strip_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value

class MealUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    description: Optional[str] = Field(default=None, min_length=1, max_length=500)
    price: Optional[float] = Field(default=None, gt=0)
    category: Optional[str] = Field(default=None, min_length=1, max_length=50)
    is_available: Optional[bool] = None

    @field_validator("name", "description", "category")
    @classmethod
    def strip_optional_text(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value

class MealResponse(MealCreate):
    id: int

    model_config = ConfigDict(from_attributes=True)

class CustomerInfo(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr
    phone: str = Field(min_length=5, max_length=30)

    @field_validator("name", "phone")
    @classmethod
    def strip_customer_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value

class DeliveryAddress(BaseModel):
    street: str = Field(min_length=1, max_length=150)
    city: str = Field(min_length=1, max_length=100)
    state: str = Field(min_length=1, max_length=100)

    @field_validator("street", "city", "state")
    @classmethod
    def strip_address_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("This field cannot be empty.")
        return value

class OrderedMeal(BaseModel):
    meal_id: int = Field(gt=0)
    quantity: int = Field(gt=0)

class OrderCreate(BaseModel):
    customer: CustomerInfo
    delivery_address: DeliveryAddress
    items: list[OrderedMeal] = Field(min_length=1)
    payment_method: PaymentMethod

class OrderUpdate(BaseModel):
    customer: Optional[CustomerInfo] = None
    delivery_address: Optional[DeliveryAddress] = None
    items: Optional[list[OrderedMeal]] = Field(default=None, min_length=1)
    payment_method: Optional[PaymentMethod] = None
    status: Optional[OrderStatus] = None

class OrderResponse(BaseModel):
    order_id: int
    customer: CustomerInfo
    delivery_address: DeliveryAddress
    items: list[dict]
    total_amount: float
    payment_method: PaymentMethod
    status: OrderStatus

def get_meal_or_404(meal_id: int) -> dict:
    for meal in meals:
        if meal["id"] == meal_id:
            return meal
    raise HTTPException(status_code=404, detail=f"Meal with ID {meal_id} was not found.")

def get_order_or_404(order_id: int) -> dict:
    for order in orders:
        if order["order_id"] == order_id:
            return order
    raise HTTPException(status_code=404, detail=f"Order with ID {order_id} was not found.")

def build_order_items(requested_items: list[OrderedMeal]) -> tuple[list[dict], float]:
    if not requested_items:
        raise HTTPException(status_code=422, detail="An order must contain at least one meal.")

    built_items = []
    total = 0.0
    for requested in requested_items:
        meal = next((m for m in meals if m["id"] == requested.meal_id), None)
        if meal is None:
            raise HTTPException(
                status_code=400,
                detail=f"Meal with ID {requested.meal_id} does not exist.",
            )
        if not meal["is_available"]:
            raise HTTPException(
                status_code=400,
                detail=f"Meal '{meal['name']}' (ID {meal['id']}) is currently unavailable.",
            )
        line_total = round(meal["price"] * requested.quantity, 2)
        built_items.append({
            "meal_id": meal["id"],
            "meal_name": meal["name"],
            "unit_price": meal["price"],
            "quantity": requested.quantity,
            "subtotal": line_total,
        })
        total += line_total
    return built_items, round(total, 2)

@app.get("/", tags=["General"])
def welcome():
    return {"message": "Welcome to NaijaChop Food Ordering API"}

@app.get("/health", tags=["General"])
def health_check():
    return {"status": "healthy"}

@app.get("/meals", response_model=list[MealResponse], tags=["Meals"])
def list_meals(
    category: Optional[str] = Query(default=None),
    is_available: Optional[bool] = Query(default=None),
    search: Optional[str] = Query(default=None, description="Case-insensitive meal-name search"),
):
    result = meals
    if category is not None:
        result = [m for m in result if m["category"].casefold() == category.casefold()]
    if is_available is not None:
        result = [m for m in result if m["is_available"] is is_available]
    if search:
        term = search.strip().casefold()
        result = [m for m in result if term in m["name"].casefold()]
    return result

@app.get("/meals/{meal_id}", response_model=MealResponse, tags=["Meals"])
def get_meal(meal_id: int):
    return get_meal_or_404(meal_id)

@app.post("/meals", response_model=MealResponse, status_code=status.HTTP_201_CREATED, tags=["Meals"])
def create_meal(payload: MealCreate):
    meal = payload.model_dump()
    meal["id"] = next(meal_ids)
    meals.append(meal)
    return meal

@app.put("/meals/{meal_id}", response_model=MealResponse, tags=["Meals"])
def update_meal(meal_id: int, payload: MealUpdate):
    meal = get_meal_or_404(meal_id)
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="Provide at least one field to update.")
    meal.update(updates)
    return meal

@app.delete("/meals/{meal_id}", status_code=status.HTTP_200_OK, tags=["Meals"])
def delete_meal(meal_id: int):
    meal = get_meal_or_404(meal_id)
    meals.remove(meal)
    return {"message": f"Meal {meal_id} deleted successfully."}

@app.get("/orders", response_model=list[OrderResponse], tags=["Orders"])
def list_orders(
    status_filter: Optional[OrderStatus] = Query(default=None, alias="status"),
    customer_email: Optional[EmailStr] = Query(default=None),
):
    result = orders
    if status_filter is not None:
        result = [o for o in result if o["status"] == status_filter]
    if customer_email is not None:
        email = str(customer_email).casefold()
        result = [o for o in result if o["customer"]["email"].casefold() == email]
    return result

@app.get("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
def get_order(order_id: int):
    return get_order_or_404(order_id)

@app.post("/orders", response_model=OrderResponse, status_code=status.HTTP_201_CREATED, tags=["Orders"])
def create_order(payload: OrderCreate):
    built_items, total = build_order_items(payload.items)
    order = {
        "order_id": next(order_ids),
        "customer": payload.customer.model_dump(),
        "delivery_address": payload.delivery_address.model_dump(),
        "items": built_items,
        "total_amount": total,
        "payment_method": payload.payment_method,
        "status": "pending",
    }
    orders.append(order)
    return order

@app.put("/orders/{order_id}", response_model=OrderResponse, tags=["Orders"])
def update_order(order_id: int, payload: OrderUpdate):
    order = get_order_or_404(order_id)
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=400, detail="Provide at least one field to update.")

    if "items" in updates and updates["items"] is not None:
        # Re-validate the nested item data and recalculate total from current meal prices.
        requested_items = [OrderedMeal.model_validate(item) for item in updates["items"]]
        built_items, total = build_order_items(requested_items)
        order["items"] = built_items
        order["total_amount"] = total
        updates.pop("items")

    for field in ("customer", "delivery_address"):
        if field in updates and updates[field] is not None:
            # Values are already validated by Pydantic; convert nested models to dicts.
            updates[field] = payload.__getattribute__(field).model_dump()

    order.update(updates)
    return order

@app.delete("/orders/{order_id}", tags=["Orders"])
def cancel_order(order_id: int):
    order = get_order_or_404(order_id)
    order["status"] = "cancelled"
    return {"message": f"Order {order_id} cancelled successfully.", "order": order}
