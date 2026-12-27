from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.order import Order
from app.services.orders import OrderError
from app.services.cart import lock_user


def calculate_status(order):

    if order.status == "CANCELLED":
        return "CANCELLED"

    elapsed = max(
        0,
        (
            datetime.now(timezone.utc)
            - order.created_at
        ).total_seconds()
    )

    if elapsed < 10:
        return "PLACED"

    if elapsed < 20:
        return "ACCEPTED"

    if elapsed < 45:
        return "PREPARING"

    if elapsed < 90:
        return "OUT_FOR_DELIVERY"

    return "DELIVERED"


def get_user_order(db, user, order_id):

    try:
        order_uuid = UUID(str(order_id))
    except (ValueError, TypeError):
        raise OrderError("Invalid order ID")

    order = db.scalar(
        select(Order)
        .where(
            Order.id == order_uuid,
            Order.user_id == user.id
        )
        .with_for_update()
    )

    if order is None:
        raise OrderError("Order not found")

    return order


def serialize_order(order):

    status = order.status

    return {
        "order_id": str(order.id),
        "status": status,
        "items": order.items,
        "total": float(order.total),
        "eta_minutes": (
            0 if status in {"DELIVERED", "CANCELLED"}
            else order.eta_minutes
        ),
        "delivery_address": order.delivery_address,
        "created_at": order.created_at.isoformat(),
        "cancelled_at": (
            order.cancelled_at.isoformat()
            if order.cancelled_at else None
        ),
        "can_cancel": status in {
            "PLACED", "ACCEPTED"
        },
        "simulation": True,
    }


def track_order(db: Session, user, order_id):

    try:
        order = get_user_order(db, user, order_id)

        order.status = calculate_status(order)

        result = serialize_order(order)

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise


def cancel_order(db: Session, user, order_id):

    try:
        user = lock_user(db, user)

        order = get_user_order(db, user, order_id)

        order.status = calculate_status(order)

        if order.status == "CANCELLED":
            raise OrderError("Order already cancelled")

        if order.status not in {"PLACED", "ACCEPTED"}:
            raise OrderError(
                f"Cannot cancel order in {order.status} stage"
            )

        order.status = "CANCELLED"
        order.cancelled_at = datetime.now(timezone.utc)

        result = serialize_order(order)

        db.commit()

        return result

    except Exception:
        db.rollback()
        raise
