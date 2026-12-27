from decimal import Decimal

from sqlalchemy import select

from app.core.database import SessionLocal
from app.models.catalog import Dish, Restaurant
from app.models.cart import CartItem
from app.models.user import User
from app.guardian.engine import GenieGuardian
from app.agent.constraints import merge_constraints
from app.services.delivery import estimate_delivery


class GuardianError(PermissionError):
    pass


class RuntimeGuardian:

    @staticmethod
    def effective_constraints(user, constraints):

        return merge_constraints(
            {
                "diet": user.diet,
                "allergens": user.allergens,
                "budget": float(user.budget)
            },
            {},
            constraints
        )

    @classmethod
    def dish_violations(
        cls, dish, restaurant, user, constraints
    ):

        effective = cls.effective_constraints(
            user, constraints
        )

        decision = GenieGuardian.validate_dish(
            dish,
            restaurant,
            effective["diet"],
            effective["allergens"]
        )

        violations = list(decision.violations)

        if restaurant.city != user.city:
            violations.append(
                "Restaurant outside customer's city"
            )

        budget = effective.get("max_budget")

        if budget is not None:

            if dish.price > Decimal(str(budget)):
                violations.append(
                    "Dish exceeds requested budget"
                )

        min_spice = effective.get("min_spice")

        if min_spice is not None:

            if dish.spice_level < min_spice:
                violations.append(
                    "Spice requirement not satisfied"
                )

        max_eta = effective.get("max_eta")

        if max_eta is not None:

            delivery = estimate_delivery(
                user, restaurant, dish.prep_minutes
            )

            if delivery["eta_minutes"] > max_eta:
                violations.append(
                    "Delivery time exceeds requested limit"
                )

        return violations

    @classmethod
    def validate_dish(
        cls, user_id, dish_id, constraints
    ):

        with SessionLocal() as db:

            user = db.get(User, user_id)
            dish = db.get(Dish, dish_id)

            if user is None or dish is None:
                raise GuardianError(
                    "Invalid user or dish"
                )

            restaurant = db.get(
                Restaurant, dish.restaurant_id
            )

            violations = cls.dish_violations(
                dish, restaurant, user, constraints
            )

            if violations:
                raise GuardianError(
                    "; ".join(violations)
                )

            return True

    @classmethod
    def validate_cart(
        cls, user_id, constraints
    ):

        with SessionLocal() as db:

            user = db.get(User, user_id)

            if user is None:
                raise GuardianError("Invalid user")

            statement = (
                select(CartItem, Dish, Restaurant)
                .join(Dish, CartItem.dish_id == Dish.id)
                .join(
                    Restaurant,
                    Dish.restaurant_id == Restaurant.id
                )
                .where(CartItem.user_id == user.id)
            )

            rows = db.execute(statement).all()

            if not rows:
                raise GuardianError("Cart is empty")

            violations = []
            total = Decimal("0.00")

            for item, dish, restaurant in rows:

                total += dish.price * item.quantity

                reasons = cls.dish_violations(
                    dish, restaurant, user, constraints
                )

                violations.extend(
                    f"{dish.name}: {reason}"
                    for reason in reasons
                )

            budget = constraints.get("max_budget")

            if budget is not None:

                if total > Decimal(str(budget)):
                    violations.append(
                        f"Cart total Rs.{total:.2f} "
                        f"exceeds budget Rs.{budget:.2f}"
                    )

            if violations:
                raise GuardianError(
                    "; ".join(violations)
                )

            return {
                "allowed": True,
                "total": float(total),
                "violations": []
            }
