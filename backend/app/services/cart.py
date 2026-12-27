from decimal import Decimal

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models.cart import CartItem
from app.models.order import OrderConfirmation
from app.models.catalog import Dish, Restaurant
from app.models.user import User
from app.guardian.engine import GenieGuardian
from app.guardian.budget import BudgetGuard, BudgetError
from app.services.delivery import estimate_delivery


class CartError(ValueError):
    pass


def lock_user(db, user):
    return db.scalar(
        select(User)
        .where(User.id == user.id)
        .with_for_update()
        .execution_options(populate_existing=True)
    )


def invalidate_confirmations(db, user_id):
    db.execute(
        update(OrderConfirmation)
        .where(
            OrderConfirmation.user_id == user_id,
            OrderConfirmation.used.is_(False)
        )
        .values(used=True)
    )


def view_cart(db: Session, user):

    statement = (
        select(CartItem, Dish, Restaurant)
        .join(Dish, CartItem.dish_id == Dish.id)
        .join(Restaurant, Dish.restaurant_id == Restaurant.id)
        .where(CartItem.user_id == user.id)
        .order_by(CartItem.created_at, CartItem.id)
    )

    items = []
    total = Decimal("0.00")
    max_eta = 0
    violations = []

    for cart_item, dish, restaurant in db.execute(statement):

        subtotal = dish.price * cart_item.quantity
        total += subtotal

        decision = GenieGuardian.validate_dish(
            dish, restaurant, user.diet, user.allergens
        )

        reasons = list(decision.violations)

        if restaurant.city != user.city:
            reasons.append("Restaurant outside user's city")

        if reasons:
            violations.append({
                "dish_id": dish.id,
                "reasons": reasons,
            })

        delivery = estimate_delivery(
            user, restaurant, dish.prep_minutes
        )

        max_eta = max(max_eta, delivery["eta_minutes"])

        items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "restaurant_id": restaurant.id,
            "restaurant_name": restaurant.name,
            "quantity": cart_item.quantity,
            "unit_price": float(dish.price),
            "subtotal": float(subtotal),
            "eta_minutes": delivery["eta_minutes"],
            "guardian_allowed": not reasons,
        })

    return {
        "items": items,
        "item_count": sum(i["quantity"] for i in items),
        "total": float(total),
        "budget": float(user.budget),
        "cart_budget_limit": (
            float(user.cart_budget_limit)
            if user.cart_budget_limit is not None
            else None
        ),
        "within_order_budget": (
            user.cart_budget_limit is None
            or total <= user.cart_budget_limit
        ),
        "within_budget": total <= Decimal(str(user.budget)),
        "eta_minutes": max_eta,
        "guardian_passed": not violations,
        "violations": violations,
        "high_value_order": total > Decimal("2000"),
    }


def add_to_cart(
    db: Session,
    user,
    dish_id: str,
    quantity: int = 1,
    operation: str = "add",
    max_budget: float | None = None,
):

    try:
        if type(quantity) is not int or not 0 <= quantity <= 50:
            raise CartError("Quantity must be an integer from 0 to 50")

        if operation not in {"add", "set", "remove"}:
            raise CartError("Invalid cart operation")

        user = lock_user(db, user)

        if user is None:
            raise CartError("User not found")

        BudgetGuard.apply_limit(user, max_budget)

        existing = db.scalar(
            select(CartItem).where(
                CartItem.user_id == user.id,
                CartItem.dish_id == dish_id
            )
        )

        if operation == "remove" or (
            operation == "set" and quantity == 0
        ):
            if existing:
                db.delete(existing)

        else:
            if quantity == 0:
                raise CartError("Quantity must be positive")

            dish = db.get(Dish, dish_id)

            if dish is None:
                raise CartError("Dish not found")

            restaurant = db.get(
                Restaurant, dish.restaurant_id
            )

            if restaurant.city != user.city:
                raise CartError("Restaurant outside user's city")

            decision = GenieGuardian.validate_dish(
                dish, restaurant, user.diet, user.allergens
            )

            if not decision.allowed:
                raise CartError(
                    "; ".join(decision.violations)
                )

            current_quantity = existing.quantity if existing else 0

            new_quantity = (
                current_quantity + quantity
                if operation == "add"
                else quantity
            )

            if new_quantity > 50:
                raise CartError("Maximum quantity is 50")

            if existing:
                existing.quantity = new_quantity
            else:
                db.add(CartItem(
                    user_id=user.id,
                    dish_id=dish_id,
                    quantity=new_quantity
                ))

        invalidate_confirmations(db, user.id)

        db.flush()
        result = view_cart(db, user)

        if operation != "remove" and not (
            operation == "set" and quantity == 0
        ):
            BudgetGuard.validate_total(
                result["total"],
                user.cart_budget_limit
            )

        if not result["items"]:
            user.cart_budget_limit = None
            result["cart_budget_limit"] = None
            result["within_order_budget"] = True

        db.commit()

        return result

    except BudgetError as error:
        db.rollback()
        raise CartError(str(error)) from error

    except Exception:
        db.rollback()
        raise
