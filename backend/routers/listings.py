import json

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Query,
    Response,
    UploadFile,
)
from fastapi.responses import FileResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from crud.listing import (
    add_listing_photos,
    create_listing,
    get_listing_by_id,
    get_listing_photo,
    get_listings,
    update_listing,
)
from database import get_db
from dependencies import get_current_user
from listing_photos import (
    delete_photo,
    delete_photos,
    photo_path,
    save_photo,
    save_photos,
    validate_photo_count,
)
from models.listing import Listing, ListingPhoto
from models.user import User
from schemas.listing import (
    ListingCreate,
    ListingResponse,
    ListingUpdate,
)


router = APIRouter(
    prefix="/listings",
    tags=["Listings"],
)


def owned_listing(
    listing_id: int,
    current_user: User,
    db: Session,
) -> Listing:
    # Lock the listing before checking or changing its photos.
    listing = get_listing_by_id(
        listing_id,
        db,
        lock=True,
    )

    if listing is None:
        raise HTTPException(
            status_code=404,
            detail="Listing not found",
        )

    if listing.seller_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot change another user's listing",
        )

    return listing


def photo_from_listing(
    listing: Listing,
    photo_id: int,
) -> ListingPhoto:
    for photo in listing.photos:
        if photo.id == photo_id:
            return photo

    raise HTTPException(
        status_code=404,
        detail="Photo not found",
    )


def commit_listing(
    db: Session,
    listing: Listing,
) -> ListingResponse:
    # Flush to obtain generated IDs and defaults.
    db.flush()

    # Validate the response before committing.
    response = ListingResponse.model_validate(listing)

    db.commit()

    return response


@router.get(
    "",
    response_model=list[ListingResponse],
)
def browse_listings(
    search: str | None = Query(
        default=None,
        max_length=150,
    ),
    course: str | None = Query(
        default=None,
        max_length=50,
    ),
    limit: int = Query(
        default=50,
        ge=1,
        le=100,
    ),
    offset: int = Query(
        default=0,
        ge=0,
    ),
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


@router.get(
    "/mine",
    response_model=list[ListingResponse],
)
def my_listings(
    limit: int = Query(
        default=50,
        ge=1,
        le=100,
    ),
    offset: int = Query(
        default=0,
        ge=0,
    ),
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


@router.get(
    "/{listing_id}",
    response_model=ListingResponse,
)
def listing_details(
    listing_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    listing = get_listing_by_id(
        listing_id,
        db,
    )

    if listing is None:
        raise HTTPException(
            status_code=404,
            detail="Listing not found",
        )

    return listing


@router.post(
    "",
    response_model=ListingResponse,
    status_code=201,
)
def post_listing(
    data: str = Form(
        ...,
        description="JSON containing the listing fields",
    ),
    photos: list[UploadFile] = File(
        ...,
        description="1 to 10 JPEG/PNG photos",
    ),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        listing_data = ListingCreate.model_validate_json(data)

    except ValidationError as error:
        raise HTTPException(
            status_code=422,
            detail=json.loads(
                error.json(
                    include_url=False,
                    include_context=False,
                    include_input=False,
                )
            ),
        ) from None

    validate_photo_count(len(photos))

    new_filenames: list[str] = []

    try:
        new_filenames = save_photos(photos)

        listing = create_listing(
            listing_data.model_dump(),
            current_user.id,
            db,
        )

        add_listing_photos(
            listing,
            new_filenames,
        )

        result = commit_listing(
            db,
            listing,
        )

    except OSError:
        db.rollback()
        delete_photos(new_filenames)

        raise HTTPException(
            status_code=503,
            detail="Could not save the photos. Please try again.",
        ) from None

    except Exception:
        db.rollback()
        delete_photos(new_filenames)
        raise

    return result


@router.patch(
    "/{listing_id}",
    response_model=ListingResponse,
)
def patch_listing(
    listing_id: int,
    data: ListingUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    changes = data.model_dump(exclude_unset=True)

    if not changes:
        raise HTTPException(
            status_code=400,
            detail="No changes provided",
        )

    try:
        listing = owned_listing(
            listing_id,
            current_user,
            db,
        )

        update_listing(
            listing,
            changes,
        )

        return commit_listing(
            db,
            listing,
        )

    except Exception:
        db.rollback()
        raise


@router.delete(
    "/{listing_id}",
    status_code=204,
)
def remove_listing(
    listing_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        listing = owned_listing(
            listing_id,
            current_user,
            db,
        )

        old_filenames = [
            photo.filename
            for photo in listing.photos
        ]

        db.delete(listing)
        db.commit()

    except Exception:
        db.rollback()
        raise

    delete_photos(old_filenames)

    return Response(status_code=204)


@router.post(
    "/{listing_id}/photos",
    response_model=ListingResponse,
)
def append_photos(
    listing_id: int,
    photos: list[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    validate_photo_count(len(photos))

    new_filenames: list[str] = []

    try:
        listing = owned_listing(
            listing_id,
            current_user,
            db,
        )

        validate_photo_count(
            len(listing.photos) + len(photos)
        )

        new_filenames = save_photos(photos)

        add_listing_photos(
            listing,
            new_filenames,
        )

        result = commit_listing(
            db,
            listing,
        )

    except OSError:
        db.rollback()
        delete_photos(new_filenames)

        raise HTTPException(
            status_code=503,
            detail="Could not save the photos. Please try again.",
        ) from None

    except Exception:
        db.rollback()
        delete_photos(new_filenames)
        raise

    return result


@router.put(
    "/{listing_id}/photos/{photo_id}",
    response_model=ListingResponse,
)
def replace_photo(
    listing_id: int,
    photo_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    new_filename: str | None = None

    try:
        listing = owned_listing(
            listing_id,
            current_user,
            db,
        )

        photo = photo_from_listing(
            listing,
            photo_id,
        )

        old_filename = photo.filename

        new_filename = save_photo(file)

        photo.filename = new_filename

        result = commit_listing(
            db,
            listing,
        )

    except OSError:
        db.rollback()
        delete_photo(new_filename)

        raise HTTPException(
            status_code=503,
            detail="Could not save the photo. Please try again.",
        ) from None

    except Exception:
        db.rollback()
        delete_photo(new_filename)
        raise

    delete_photo(old_filename)

    return result


@router.delete(
    "/{listing_id}/photos/{photo_id}",
    response_model=ListingResponse,
)
def remove_photo(
    listing_id: int,
    photo_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        listing = owned_listing(
            listing_id,
            current_user,
            db,
        )

        photo = photo_from_listing(
            listing,
            photo_id,
        )

        if len(listing.photos) <= 1:
            raise HTTPException(
                status_code=409,
                detail=(
                    "A listing must keep at least one photo. "
                    "Replace it instead."
                ),
            )

        old_filename = photo.filename

        listing.photos.remove(photo)

        result = commit_listing(
            db,
            listing,
        )

    except Exception:
        db.rollback()
        raise

    delete_photo(old_filename)

    return result


@router.get(
    "/{listing_id}/photos/{photo_id}",
    response_class=FileResponse,
)
def view_photo(
    listing_id: int,
    photo_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    photo = get_listing_photo(
        listing_id,
        photo_id,
        db,
    )

    if photo is None:
        raise HTTPException(
            status_code=404,
            detail="Photo not found",
        )

    path = photo_path(photo.filename)

    if not path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Photo file not found",
        )

    return FileResponse(
        path,
        media_type="image/jpeg",
        headers={"Cache-Control": "no-store"},
    )