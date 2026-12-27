from typing import Literal

from pydantic import BaseModel, Field, model_validator


DietType = Literal["veg", "egg", "nonveg"]

OrderStatus = Literal[
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED",
    "CANCELLED"
]


class SearchDish(BaseModel):

    restaurant_id: str
    restaurant_name: str
    cuisine: str
    restaurant_rating: float
    dish_id: str
    dish_name: str
    price: float = Field(ge=0)
    diet: DietType
    allergens: list[str]
    spice_level: int = Field(ge=0, le=5)
    dish_rating: float
    eta_minutes: int = Field(ge=0)
    distance_km: float
    delivery_category: str
    approximate_location: bool


class SearchResponse(BaseModel):

    count: int
    results: list[SearchDish]


class MenuDish(BaseModel):

    dish_id: str
    name: str
    price: float
    veg_type: DietType
    jain_friendly: bool
    allergens: list[str]
    spice_level: int
    rating: float
    eta_minutes: int
    delivery_category: str
    approximate_location: bool


class MenuResponse(BaseModel):

    restaurant_id: str
    restaurant_name: str
    cuisine: str
    rating: float
    total_dishes: int
    matching_dishes: int
    guardian_blocked: int
    menu: list[MenuDish]


class CartItemResponse(BaseModel):

    dish_id: str
    dish_name: str
    restaurant_id: str
    restaurant_name: str
    quantity: int = Field(ge=1, le=50)
    unit_price: float
    subtotal: float
    eta_minutes: int
    guardian_allowed: bool


class GuardianViolation(BaseModel):

    dish_id: str
    reasons: list[str]


class CartResponse(BaseModel):

    items: list[CartItemResponse]
    item_count: int
    total: float = Field(ge=0)
    budget: float
    within_budget: bool
    cart_budget_limit: float | None = None
    within_order_budget: bool
    eta_minutes: int
    guardian_passed: bool
    violations: list[GuardianViolation]
    high_value_order: bool


class PreviewResponse(BaseModel):

    status: Literal["AWAITING_CONFIRMATION"]
    confirmation_id: str
    expires_at: str
    cart: CartResponse
    double_confirmation_required: bool
    message: str


class SecondConfirmationResponse(BaseModel):

    status: Literal["SECOND_CONFIRMATION_REQUIRED"]
    confirmation_id: str
    total: float
    message: str


class PlacedOrderResponse(BaseModel):

    status: Literal["PLACED"]
    order_id: str
    total: float
    eta_minutes: int
    message: str


class TrackingResponse(BaseModel):

    order_id: str
    status: OrderStatus
    items: list[CartItemResponse]
    total: float
    eta_minutes: int
    delivery_address: str
    created_at: str
    cancelled_at: str | None = None
    can_cancel: bool
    simulation: bool


class ErrorResponse(BaseModel):

    error: str


class CheckoutResponse(BaseModel):

    status: Literal[
        "PLACED",
        "SECOND_CONFIRMATION_REQUIRED"
    ]

    total: float
    message: str

    order_id: str | None = None
    confirmation_id: str | None = None
    eta_minutes: int | None = None

    @model_validator(mode="after")
    def validate_checkout_state(self):

        if self.status == "PLACED":

            if not self.order_id or self.eta_minutes is None:
                raise ValueError("Incomplete placed order")

            if self.confirmation_id is not None:
                raise ValueError("Unexpected confirmation ID")

        else:

            if not self.confirmation_id:
                raise ValueError("Missing second confirmation ID")

            if self.order_id is not None:
                raise ValueError("Order placed prematurely")

        return self
