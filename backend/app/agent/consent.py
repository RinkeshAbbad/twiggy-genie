import re


class ConsentManager:

    APPROVALS = {
        "yes",
        "confirm",
        "yes confirm",
        "confirm order",
        "place order",
        "yes place order",
        "go ahead",
        "proceed",
        "haan",
        "ha",
        "haan karo",
        "haan kar do",
        "order kar do",
        "confirm karo",
        "yes please",
        "haan order kar do",
        "हाँ",
        "हाँ कर दो",
        "ऑर्डर कर दो"
    }

    @staticmethod
    def normalize(message: str) -> str:

        message = message.lower().strip()

        message = re.sub(
            r"[.!?,]+", "", message
        )

        return " ".join(message.split())

    @classmethod
    def is_explicit_approval(
        cls, message: str
    ) -> bool:

        return (
            cls.normalize(message)
            in cls.APPROVALS
        )

    @classmethod
    def can_place_order(
        cls,
        message: str,
        pending_confirmation_id: str | None
    ) -> bool:

        return bool(
            pending_confirmation_id
            and cls.is_explicit_approval(message)
        )
