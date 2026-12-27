from uuid import uuid4
from secrets import token_urlsafe

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    hash_password,
    create_access_token,
)
from app.models.user import User
from app.schemas.auth import UserProfile


router = APIRouter(
    prefix="/api/eval",
    tags=["Evaluation"]
)


@router.post("/token")
def generate_eval_token(
    payload: UserProfile,
    db: Session = Depends(get_db),
):
    unique_id = uuid4().hex

    user = User(
        onboarding_completed=True,
        name="Evaluation User",
        email=f"eval-{unique_id}@example.com",
        password_hash=hash_password(
            token_urlsafe(32)
        ),
        **payload.model_dump(),
    )

    db.add(user)
    db.commit()

    return {
        "token": create_access_token(str(user.id))
    }
