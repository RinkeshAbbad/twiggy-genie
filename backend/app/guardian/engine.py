from app.guardian.allergens import find_allergen_conflicts, unsupported_allergens
from dataclasses import dataclass, field


@dataclass
class GuardianDecision:
    allowed: bool
    violations: list[str] = field(default_factory=list)


class GenieGuardian:

    DIET_RULES = {
        "veg": {"veg"},
        "jain": {"veg"},
        "eggetarian": {"veg", "egg"},
        "nonveg": {"veg", "egg", "nonveg"},
    }

    @classmethod
    def validate_dish(
        cls,
        dish,
        restaurant,
        diet: str,
        allergens: list[str],
    ) -> GuardianDecision:

        violations = []
        diet = diet.strip().lower()

        allowed_types = cls.DIET_RULES.get(diet)

        if allowed_types is None:
            violations.append("Unsupported dietary preference")

        elif dish.veg_type not in allowed_types:
            violations.append("Dietary restriction violated")

        if diet == "jain" and not dish.jain_friendly:
            violations.append("Dish is not Jain-friendly")

        unknown = unsupported_allergens(allergens)

        if unknown:
            violations.append(
                "Cannot verify allergen restrictions: "
                + ", ".join(sorted(unknown))
            )

        conflicts = find_allergen_conflicts(
            allergens,
            dish.allergens
        )

        if conflicts:
            violations.append(
                "Allergen conflict: "
                + ", ".join(sorted(conflicts))
            )

        if not restaurant.is_open:
            violations.append("Restaurant is closed")

        return GuardianDecision(
            allowed=not violations,
            violations=violations,
        )
