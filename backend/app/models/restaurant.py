from sqlalchemy import String, Float, Integer, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Restaurant(Base):

    __tablename__ = "restaurants"

    id: Mapped[str] = mapped_column(
        String(20),
        primary_key=True
    )

    name: Mapped[str] = mapped_column(String(150))

    city: Mapped[str] = mapped_column(
        String(100),
        index=True
    )

    cuisine: Mapped[str] = mapped_column(String(100))

    description: Mapped[str] = mapped_column(Text)

    lat: Mapped[float] = mapped_column(Float)

    lng: Mapped[float] = mapped_column(Float)

    rating: Mapped[float] = mapped_column(Float)

    open_hours: Mapped[str] = mapped_column(String(50))

    is_open: Mapped[bool] = mapped_column(
        Boolean,
        default=True
    )

    price_band: Mapped[int] = mapped_column(Integer)