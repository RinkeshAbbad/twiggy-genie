import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String, Integer, Numeric, Boolean,
    DateTime, ForeignKey, CheckConstraint, func
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class OrderConfirmation(Base):
    __tablename__ = "order_confirmations"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"),
        index=True
    )

    cart_hash: Mapped[str] = mapped_column(String(64))

    total: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    high_value: Mapped[bool] = mapped_column(
        Boolean, default=False
    )

    confirmation_stage: Mapped[int] = mapped_column(
        Integer, default=1
    )

    used: Mapped[bool] = mapped_column(
        Boolean, default=False
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True)
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"),
        index=True
    )

    confirmation_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("order_confirmations.id"),
        unique=True
    )

    items: Mapped[list] = mapped_column(JSONB)

    total: Mapped[Decimal] = mapped_column(Numeric(10, 2))

    status: Mapped[str] = mapped_column(
        String(30), default="PLACED"
    )

    delivery_address: Mapped[str] = mapped_column(
        String(500)
    )

    eta_minutes: Mapped[int] = mapped_column(Integer)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    cancelled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    __table_args__ = (
        CheckConstraint("total >= 0"),
        CheckConstraint("eta_minutes >= 0"),
        CheckConstraint(
            "status IN ('PLACED', 'ACCEPTED', "
            "'PREPARING', 'OUT_FOR_DELIVERY', "
            "'DELIVERED', 'CANCELLED')"
        ),
    )
