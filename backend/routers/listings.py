from fastapi import (
    APIRouter,
    Depends,
    File,
    HTTPException,
    Query,
    Response,
    UploadFile,
)
from fastapi.responses import FileResponse
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from crud.listing import (
    create_listing,
    get_listing_by_id,
    get_listings,
    update_listing,
)
from database import get_db
from dependencies import get_current_user
from listing_photos import delete_photo, photo_path, save_photo
from models.listing import Listing
from models.user import User
from schemas.listing import (
    ListingCreate,
    ListingResponse,
    ListingUpdate,
)


router = APIRouter(prefix="/listings", tags=["Listings"])


def owned_listing(
    listing_id: int,
    current_user: User,
    db: Session,
) -> Listing:
    listing = get_listing_by_id(listing_id, db, lock=True)

    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")

    if listing.seller_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You can only modify your own listings",
        )

    return listing


@router.get("", response_model=list[ListingResponse])
def browse_listings(
    search: str | None = Query(default=None, max_length=150),
    course: str | None = Query(default=None, max_length=50),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_listings(
        db,
        search=search,
        course=course,
        limit=limit,
        offset=offset,
    )


@router.get("/mine", response_model=list[ListingResponse])
def my_listings(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_listings(
        db,
        seller_id=current_user.id,
        include_sold=True,
        limit=limit,
        offset=offset,
    )


@router.get("/{listing_id}", response_model=ListingResponse)
def listing_details(
    listing_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    listing = get_listing_by_id(listing_id, db)

    if listing is None:
        raise HTTPException(status_code=404, detail="Listing not found")

    return listing


@router.post("", response_model=ListingResponse, status_code=201)
def add_listing(
    data: ListingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        listing = create_listing(
            data.model_dump(), current_user.id, db
        )
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

    db.refresh(listing)
    return listing


@router.patch("/{listing_id}", response_model=ListingResponse)
def edit_listing(
    listing_id: int,
    data: ListingUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    changes = data.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(status_code=400, detail="No changes provided")

    try:
        listing = owned_listing(listing_id, current_user, db)
        update_listing(listing, changes)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

    db.refresh(listing)
    return listing


@router.delete("/{listing_id}", status_code=204)
def remove_listing(
    listing_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        listing = owned_listing(listing_id, current_user, db)
        old_photo = listing.photo_filename
        db.delete(listing)
        db.commit()
    except SQLAlchemyError:
        db.rollback()
        raise

    delete_photo(old_photo)
    return Response(status_code=204)


@router.post("/{listing_id}/photo", response_model=ListingResponse)
def upload_listing_photo(
    listing_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    new_photo = None

    try:
        listing = owned_listing(listing_id, current_user, db)
        old_photo = listing.photo_filename
        new_photo = save_photo(file)
        listing.photo_filename = new_photo
        db.commit()

    except SQLAlchemyError:
        db.rollback()
        delete_photo(new_photo)
        raise

    except OSError:
        db.rollback()
        delete_photo(new_photo)
        raise HTTPException(
            status_code=503,
            detail="Could not save the photo. Please try again.",
        ) from None

    delete_photo(old_photo)
    db.refresh(listing)
    return listing


@router.get("/{listing_id}/photo", response_class=FileResponse)
def view_listing_photo(
    listing_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    listing = get_listing_by_id(listing_id, db)

    if listing is None or listing.photo_filename is None:
        raise HTTPException(status_code=404, detail="Photo not found")

    path = photo_path(listing.photo_filename)

    if not path.is_file():
        raise HTTPException(status_code=404, detail="Photo not found")

    return FileResponse(
        path,
        media_type="image/jpeg",
        headers={"Cache-Control": "no-store"},
    )