from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.dependencies import get_commerce_user
from app.models.user import User
from app.models.order import Order
from app.services import cart, orders, tracking
from app.mcp.schemas import (
    CartResponse,
    PreviewResponse,
    CheckoutResponse,
    TrackingResponse
)


router = APIRouter(
    prefix="/api/commerce",
    tags=["Commerce"]
)


class CartRequest(BaseModel):

    dish_id: str
    quantity: int = Field(default=1, ge=0, le=50)
    operation: Literal["add", "set", "remove"] = "add"
    max_budget: float | None = Field(
        default=None, gt=0, le=1000000
    )


class PreviewRequest(BaseModel):

    max_budget: float | None = Field(
        default=None, gt=0, le=1000000
    )


class CheckoutRequest(BaseModel):

    confirmation_id: str


def execute(service, db, user, *args, **kwargs):

    try:
        return service(db, user, *args, **kwargs)

    except (cart.CartError, orders.OrderError) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


@router.get("/cart", response_model=CartResponse)
def get_cart(
    db: Session = Depends(get_db),
    user: User = Depends(get_commerce_user)
):
    return execute(cart.view_cart, db, user)


@router.post("/cart", response_model=CartResponse)
def update_cart(
    request: CartRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_commerce_user)
):
    return execute(
        cart.add_to_cart,
        db,
        user,
        **request.model_dump()
    )


@router.post("/preview", response_model=PreviewResponse)
def preview(
    request: PreviewRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_commerce_user)
):
    return execute(
        orders.preview_order,
        db,
        user,
        max_budget=request.max_budget
    )


@router.post("/checkout", response_model=CheckoutResponse)
def checkout(
    request: CheckoutRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_commerce_user)
):
    return execute(
        orders.place_order,
        db,
        user,
        request.confirmation_id
    )


@router.get("/orders", response_model=list[TrackingResponse])
def list_orders(
    db: Session = Depends(get_db),
    user: User = Depends(get_commerce_user)
):
    records = db.scalars(
        select(Order)
        .where(Order.user_id == user.id)
        .order_by(Order.created_at.desc())
        .limit(50)
        .with_for_update()
    ).all()

    results = []

    for order in records:
        order.status = tracking.calculate_status(order)
        results.append(tracking.serialize_order(order))

    db.commit()

    return results


@router.get(
    "/orders/{order_id}",
    response_model=TrackingResponse
)
def track(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_commerce_user)
):
    return execute(
        tracking.track_order,
        db,
        user,
        order_id
    )


@router.post(
    "/orders/{order_id}/cancel",
    response_model=TrackingResponse
)
def cancel(
    order_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(get_commerce_user)
):
    return execute(
        tracking.cancel_order,
        db,
        user,
        order_id
    )
