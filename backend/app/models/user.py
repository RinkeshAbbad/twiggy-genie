from sqlalchemy import Boolean
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String, Float, Numeric, DateTime,
    CheckConstraint, func
)
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class User(Base):

    onboarding_completed: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default="false"
    )

    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    name: Mapped[str] = mapped_column(String(100))

    email: Mapped[str] = mapped_column(
        String(255), unique=True, index=True
    )

    password_hash: Mapped[str] = mapped_column(String(255))

    city: Mapped[str] = mapped_column(String(100))

    address: Mapped[str] = mapped_column(
        String(500), default=""
    )

    lat: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )

    lng: Mapped[float | None] = mapped_column(
        Float, nullable=True
    )

    diet: Mapped[str] = mapped_column(
        String(20), default="nonveg"
    )

    allergens: Mapped[list[str]] = mapped_column(
        ARRAY(String), default=list
    )

    budget: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), default=500
    )

    cart_budget_limit: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2), nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "diet IN ('veg', 'jain', 'eggetarian', 'nonveg')"
        ),
        CheckConstraint("budget > 0"),
        CheckConstraint("lat BETWEEN -90 AND 90"),
        CheckConstraint("lng BETWEEN -180 AND 180"),
    )
