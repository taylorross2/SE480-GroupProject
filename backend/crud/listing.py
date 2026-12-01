from typing import Any

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from models.listing import Listing, ListingPhoto


def get_listing_by_id(
    listing_id: int,
    db: Session,
    *,
    lock: bool = False,
) -> Listing | None:
    query = select(Listing).where(Listing.id == listing_id)

    if lock:
        query = query.with_for_update()

    return db.scalar(query)


def get_listings(
    db: Session,
    *,
    search: str | None = None,
    course: str | None = None,
    seller_id: int | None = None,
    include_sold: bool = False,
    limit: int = 50,
    offset: int = 0,
) -> list[Listing]:
    query = select(Listing)

    if not include_sold:
        query = query.where(Listing.is_sold.is_(False))

    if seller_id is not None:
        query = query.where(Listing.seller_id == seller_id)

    if search and search.strip():
        term = search.strip()

        query = query.where(
            or_(
                Listing.title.icontains(term, autoescape=True),
                Listing.description.icontains(
                    term,
                    autoescape=True,
                ),
                Listing.course.icontains(term, autoescape=True),
            )
        )

    if course and course.strip():
        query = query.where(
            Listing.course == course.strip().upper()
        )

    query = (
        query.order_by(
            Listing.created_at.desc(),
            Listing.id.desc(),
        )
        .limit(limit)
        .offset(offset)
    )

    return list(db.scalars(query))


def create_listing(
    data: dict[str, Any],
    seller_id: int,
    db: Session,
) -> Listing:
    listing = Listing(
        seller_id=seller_id,
        photos=[],
        **data,
    )

    db.add(listing)

    return listing


def update_listing(
    listing: Listing,
    changes: dict[str, Any],
) -> Listing:
    for field, value in changes.items():
        setattr(listing, field, value)

    return listing


def add_listing_photos(
    listing: Listing,
    filenames: list[str],
) -> None:
    next_position = max(
        (photo.position for photo in listing.photos),
        default=-1,
    ) + 1

    for position, filename in enumerate(
        filenames,
        start=next_position,
    ):
        listing.photos.append(
            ListingPhoto(
                filename=filename,
                position=position,
            )
        )


def get_listing_photo(
    listing_id: int,
    photo_id: int,
    db: Session,
) -> ListingPhoto | None:
    query = select(ListingPhoto).where(
        ListingPhoto.listing_id == listing_id,
        ListingPhoto.id == photo_id,
    )

    return db.scalar(query)