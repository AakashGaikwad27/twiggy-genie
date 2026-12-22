from uuid import uuid4
from datetime import datetime, timezone

from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    DateTime,
    JSON
)

from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Order(Base):

    __tablename__ = "orders"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    restaurant_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("restaurants.id"),
        nullable=False
    )

    confirmation_id: Mapped[str] = mapped_column(
        String(64),
        ForeignKey("order_confirmations.id"),
        unique=True,
        nullable=False
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="PLACED",
        nullable=False
    )

    subtotal: Mapped[int] = mapped_column(Integer)

    delivery_fee: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    taxes: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    total_amount: Mapped[int] = mapped_column(Integer)

    delivery_address: Mapped[str] = mapped_column(
        String(500)
    )

    city: Mapped[str] = mapped_column(String(100))

    estimated_delivery_minutes: Mapped[int] = mapped_column(
        Integer
    )

    profile_snapshot: Mapped[dict] = mapped_column(
        JSON,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    cancelled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )
