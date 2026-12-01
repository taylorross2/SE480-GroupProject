from io import BytesIO
import logging
from pathlib import Path
import re
from uuid import uuid4
import warnings

from fastapi import HTTPException, UploadFile
from PIL import Image, ImageOps, UnidentifiedImageError


logger = logging.getLogger(__name__)

UPLOAD_DIR = Path(__file__).resolve().parent / "uploads" / "listings"
MAX_UPLOAD_BYTES = 5 * 1024 * 1024
MAX_PIXELS = 20_000_000


def photo_path(filename: str) -> Path:
    if re.fullmatch(r"[0-9a-f]{32}\.jpg", filename) is None:
        raise ValueError("Invalid stored photo filename")

    return UPLOAD_DIR / filename


def delete_photo(filename: str | None) -> None:
    if filename is None:
        return

    try:
        photo_path(filename).unlink(missing_ok=True)
    except (OSError, ValueError):
        logger.warning("Could not remove a listing photo", exc_info=True)


def save_photo(upload: UploadFile) -> str:
    contents = upload.file.read(MAX_UPLOAD_BYTES + 1)

    if not contents:
        raise HTTPException(status_code=400, detail="The photo is empty")

    if len(contents) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail="Photos must be 5 MiB or smaller",
        )

    output = BytesIO()

    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)

            with Image.open(
                BytesIO(contents), formats=["JPEG", "PNG"]
            ) as source:
                if source.width * source.height > MAX_PIXELS:
                    raise HTTPException(
                        status_code=413,
                        detail="Photo dimensions are too large",
                    )

                image = ImageOps.exif_transpose(source)
                image.thumbnail((1600, 1600))

                with image.convert("RGB") as converted:
                    converted.save(output, format="JPEG", quality=85)

    except (Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise HTTPException(
            status_code=413,
            detail="Photo dimensions are too large",
        ) from None

    except (UnidentifiedImageError, OSError, ValueError):
        raise HTTPException(
            status_code=400,
            detail="Upload a valid JPEG or PNG photo",
        ) from None

    filename = f"{uuid4().hex}.jpg"
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    try:
        photo_path(filename).write_bytes(output.getvalue())
    except OSError:
        delete_photo(filename)
        raise

    return filename