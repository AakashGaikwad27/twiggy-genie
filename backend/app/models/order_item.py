from uuid import uuid4

from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    CheckConstraint
)

from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class OrderItem(Base):

    __tablename__ = "order_items"

    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="ck_order_item_quantity"
        ),
    )

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4())
    )

    order_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("orders.id"),
        nullable=False,
        index=True
    )

    dish_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("dishes.id"),
        nullable=False
    )

    dish_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    quantity: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    unit_price: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    subtotal: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )