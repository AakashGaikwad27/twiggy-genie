from datetime import datetime, timezone

from sqlalchemy import (
    String,
    ForeignKey,
    DateTime,
    Boolean,
    JSON
)

from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class OrderConfirmation(Base):

    __tablename__ = "order_confirmations"

    id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True
    )

    user_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )

    cart_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("carts.id"),
        nullable=False
    )

    cart_fingerprint: Mapped[str] = mapped_column(
        String(64),
        nullable=False
    )

    preview_data: Mapped[dict] = mapped_column(
        JSON,
        nullable=False
    )

    used: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    requires_extra_confirmation: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )