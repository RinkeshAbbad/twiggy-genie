from decimal import Decimal, InvalidOperation


class BudgetError(ValueError):
    pass


class BudgetGuard:

    @staticmethod
    def normalize(value):

        try:
            amount = Decimal(str(value))

            if not amount.is_finite():
                raise BudgetError("Invalid spending limit")

            if not Decimal("0.01") <= amount <= Decimal("1000000"):
                raise BudgetError("Invalid spending limit")

            rounded = amount.quantize(Decimal("0.01"))

            if rounded != amount:
                raise BudgetError("Use at most two decimal places")

            return rounded

        except (InvalidOperation, TypeError, ValueError) as error:
            raise BudgetError("Invalid spending limit") from error

    @classmethod
    def apply_limit(cls, user, requested_limit=None):

        if requested_limit is not None:

            requested = cls.normalize(requested_limit)

            if user.cart_budget_limit is None:
                user.cart_budget_limit = requested
            else:
                user.cart_budget_limit = min(
                    user.cart_budget_limit,
                    requested
                )

        return user.cart_budget_limit

    @staticmethod
    def validate_total(total, limit):

        if limit is None:
            return

        amount = Decimal(str(total))

        if amount > limit:
            raise BudgetError(
                f"Cart total Rs.{amount:.2f} exceeds "
                f"the spending limit of Rs.{limit:.2f}"
            )
