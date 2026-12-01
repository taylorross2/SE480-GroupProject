from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    false,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database import Base


class Listing(Base):
    __tablename__ = "listings"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    seller_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    title: Mapped[str] = mapped_column(String(150), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    course: Mapped[str | None] = mapped_column(String(50), nullable=True)

    is_sold: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=false(),
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    photos: Mapped[list["ListingPhoto"]] = relationship(
        back_populates="listing",
        cascade="all, delete-orphan",
        passive_deletes=True,
        lazy="selectin",
        order_by="(ListingPhoto.position, ListingPhoto.id)",
    )


class ListingPhoto(Base):
    __tablename__ = "listing_photos"

    __table_args__ = (
        UniqueConstraint(
            "listing_id",
            "position",
            name="uq_listing_photos_position",
        ),
        CheckConstraint(
            "position >= 0",
            name="ck_listing_photos_position_nonnegative",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    listing_id: Mapped[int] = mapped_column(
        ForeignKey("listings.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    filename: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
    )

    position: Mapped[int] = mapped_column(Integer, nullable=False)

    listing: Mapped[Listing] = relationship(back_populates="photos")

    @property
    def photo_url(self) -> str:
        return f"/listings/{self.listing_id}/photos/{self.id}"