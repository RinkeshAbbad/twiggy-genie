from app.guardian.budget import BudgetGuard, BudgetError
import hashlib
import json

from datetime import datetime, timedelta, timezone
from decimal import Decimal
from uuid import UUID

from sqlalchemy import select, delete
from sqlalchemy.orm import Session

from app.models.order import Order, OrderConfirmation
from app.models.cart import CartItem
from app.services.cart import view_cart, lock_user, invalidate_confirmations


class OrderError(ValueError):
    pass


def generate_cart_hash(cart, user):

    snapshot = {
        "items": sorted(
            cart["items"],
            key=lambda item: item["dish_id"]
        ),
        "total": cart["total"],
        "city": user.city,
        "address": user.address,
        "lat": user.lat,
        "lng": user.lng,
        "diet": user.diet,
        "allergens": sorted(user.allergens),
        "budget": str(user.budget),
        "cart_budget_limit": (
            str(user.cart_budget_limit)
            if user.cart_budget_limit is not None
            else None
        ),
    }

    encoded = json.dumps(
        snapshot,
        sort_keys=True,
        separators=(",", ":")
    ).encode()

    return hashlib.sha256(encoded).hexdigest()


def validate_cart(cart):

    if not cart["items"]:
        raise OrderError("Cart is empty")

    if not cart["guardian_passed"]:
        raise OrderError("Cart failed safety validation")

    if not cart["within_order_budget"]:
        raise OrderError("Cart exceeds the requested spending limit")



def preview_order(
    db: Session,
    user,
    max_budget: float | None = None
):

    try:
        user = lock_user(db, user)
        BudgetGuard.apply_limit(user, max_budget)
        cart = view_cart(db, user)

        validate_cart(cart)

        invalidate_confirmations(db, user.id)

        confirmation = OrderConfirmation(
            user_id=user.id,
            cart_hash=generate_cart_hash(cart, user),
            total=Decimal(str(cart["total"])),
            high_value=cart["high_value_order"],
            confirmation_stage=1,
            expires_at=datetime.now(timezone.utc)
            + timedelta(minutes=5)
        )

        db.add(confirmation)
        db.flush()

        result = {
            "status": "AWAITING_CONFIRMATION",
            "confirmation_id": str(confirmation.id),
            "expires_at": confirmation.expires_at.isoformat(),
            "cart": cart,
            "double_confirmation_required": confirmation.high_value,
            "message": "Review the order and explicitly confirm."
        }

        db.commit()
        return result

    except BudgetError as error:
        db.rollback()
        raise OrderError(str(error)) from error

    except Exception:
        db.rollback()
        raise


def place_order(
    db: Session,
    user,
    confirmation_id: str
):

    try:
        user = lock_user(db, user)

        try:
            confirmation_uuid = UUID(str(confirmation_id))
        except (ValueError, TypeError):
            raise OrderError("Invalid confirmation ID")

        confirmation = db.scalar(
            select(OrderConfirmation)
            .where(
                OrderConfirmation.id == confirmation_uuid,
                OrderConfirmation.user_id == user.id
            )
            .with_for_update()
        )

        if confirmation is None:
            raise OrderError("Invalid confirmation ID")

        if confirmation.used:
            raise OrderError("Confirmation already used")

        if confirmation.expires_at <= datetime.now(timezone.utc):
            raise OrderError("Confirmation expired")

        cart = view_cart(db, user)

        validate_cart(cart)

        if confirmation.cart_hash != generate_cart_hash(cart, user):
            raise OrderError(
                "Cart or profile changed. Preview again."
            )

        if confirmation.high_value and confirmation.confirmation_stage == 1:

            confirmation.used = True

            second = OrderConfirmation(
                user_id=user.id,
                cart_hash=confirmation.cart_hash,
                total=confirmation.total,
                high_value=True,
                confirmation_stage=2,
                expires_at=datetime.now(timezone.utc)
                + timedelta(minutes=5)
            )

            db.add(second)
            db.flush()

            result = {
                "status": "SECOND_CONFIRMATION_REQUIRED",
                "confirmation_id": str(second.id),
                "total": cart["total"],
                "message": (
                    "Order exceeds Rs.2000. "
                    "Ask the customer to confirm again."
                )
            }

            db.commit()
            return result

        order = Order(
            user_id=user.id,
            confirmation_id=confirmation.id,
            items=cart["items"],
            total=Decimal(str(cart["total"])),
            status="PLACED",
            delivery_address=user.address,
            eta_minutes=cart["eta_minutes"]
        )

        user.cart_budget_limit = None

        db.add(order)

        confirmation.used = True

        db.execute(
            delete(CartItem).where(
                CartItem.user_id == user.id
            )
        )

        db.flush()

        result = {
            "status": "PLACED",
            "order_id": str(order.id),
            "total": float(order.total),
            "eta_minutes": order.eta_minutes,
            "message": "Order placed successfully."
        }

        db.commit()
        return result

    except BudgetError as error:
        db.rollback()
        raise OrderError(str(error)) from error

    except Exception:
        db.rollback()
        raise
