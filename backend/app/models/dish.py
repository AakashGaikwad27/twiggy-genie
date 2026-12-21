from sqlalchemy import (
    String,
    Integer,
    Float,
    Boolean,
    ForeignKey,
    JSON
)
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Dish(Base):

    __tablename__ = "dishes"

    id: Mapped[str] = mapped_column(
        String(20),
        primary_key=True
    )

    restaurant_id: Mapped[str] = mapped_column(
        ForeignKey("restaurants.id"),
        index=True
    )

    name: Mapped[str] = mapped_column(String(150))

    veg_type: Mapped[str] = mapped_column(String(20))

    jain_friendly: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    spice_level: Mapped[int] = mapped_column(Integer)

    allergens: Mapped[list[str]] = mapped_column(
        JSON,
        default=list
    )

    price: Mapped[int] = mapped_column(Integer)

    prep_minutes: Mapped[int] = mapped_column(Integer)

    rating: Mapped[float] = mapped_column(Float)