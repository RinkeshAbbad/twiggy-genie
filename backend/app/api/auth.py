from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from app.models.user import User
from app.schemas.auth import (
    SignupRequest,
    RegisterRequest,
    LoginRequest,
    TokenResponse,
    UserProfile,
)
from app.api.dependencies import get_current_user


router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/signup", response_model=TokenResponse, status_code=201)
def signup(
    payload: SignupRequest,
    db: Session = Depends(get_db),
):
    email = payload.email.lower()

    existing = db.scalar(
        select(User).where(User.email == email)
    )

    if existing:
        raise HTTPException(409, "Email already registered")

    user = User(
        **payload.model_dump(exclude={"password", "email"}),
        email=email,
        password_hash=hash_password(payload.password),
        onboarding_completed=True,
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Account could not be created")

    return TokenResponse(
        token=create_access_token(str(user.id))
    )


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    db: Session = Depends(get_db),
):
    user = db.scalar(
        select(User).where(
            User.email == payload.email.lower()
        )
    )

    if not user or not verify_password(
        payload.password, user.password_hash
    ):
        raise HTTPException(401, "Invalid credentials")

    return TokenResponse(
        token=create_access_token(str(user.id))
    )


def serialize_profile(user: User):
    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email,
        "city": user.city,
        "diet": user.diet,
        "allergens": user.allergens,
        "budget": float(user.budget),
        "address": user.address,
        "lat": user.lat,
        "lng": user.lng,
        "onboarding_completed": user.onboarding_completed,
    }


@router.get("/me")
def profile(user: User = Depends(get_current_user)):
    return serialize_profile(user)


@router.put("/me")
def update_profile(
    payload: UserProfile,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    for key, value in payload.model_dump().items():
        setattr(user, key, value)

    db.commit()

    return serialize_profile(user)



@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=201
)
def register(
    payload: RegisterRequest,
    db: Session = Depends(get_db),
):
    email = payload.email.lower().strip()

    existing = db.scalar(
        select(User).where(User.email == email)
    )

    if existing:
        raise HTTPException(
            409, "Email already registered. Please sign in."
        )

    user = User(
        name=payload.name.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        city="Pune",
        diet="veg",
        allergens=[],
        budget=500,
        address="",
        onboarding_completed=False,
    )

    db.add(user)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Account could not be created")

    return TokenResponse(
        token=create_access_token(str(user.id))
    )


@router.post("/onboarding/complete")
def complete_onboarding(
    payload: UserProfile,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    for key, value in payload.model_dump().items():
        setattr(user, key, value)

    user.onboarding_completed = True

    db.commit()

    return serialize_profile(user)
