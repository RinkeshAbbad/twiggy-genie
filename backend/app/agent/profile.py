from uuid import UUID

from app.core.database import SessionLocal
from app.core.security import decode_access_token
from app.models.user import User


def load_profile(token: str):

    user_id = UUID(decode_access_token(token))

    with SessionLocal() as db:

        user = db.get(User, user_id)

        if user is None:
            raise PermissionError("User not found")

        return {
            "id": str(user.id),
            "city": user.city,
            "diet": user.diet,
            "allergens": list(user.allergens),
            "budget": float(user.budget)
        }
