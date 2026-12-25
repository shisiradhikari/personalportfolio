import io
import uuid
from pathlib import Path

from PIL import Image, ImageOps, UnidentifiedImageError

from app.core.exceptions import InvalidInput

MAX_BYTES = 5 * 1024 * 1024
MAX_PIXELS = 40_000_000
MAX_SIDE = 1600


def save_image(data: bytes, media_dir: Path) -> str:
    """Re-encode to WebP. This proves it is an image and drops metadata such as GPS location."""
    if len(data) > MAX_BYTES:
        raise InvalidInput("The image is larger than 5 MB.")
    try:
        with Image.open(io.BytesIO(data), formats=["JPEG", "PNG", "WEBP"]) as source:
            if source.width * source.height > MAX_PIXELS:
                raise InvalidInput("The image has too many pixels.")
            image = ImageOps.exif_transpose(source)
            image = image.convert("RGBA" if image.has_transparency_data else "RGB")
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError):
        raise InvalidInput("Please upload a JPEG, PNG or WebP image.") from None
    image.thumbnail((MAX_SIDE, MAX_SIDE))
    name = f"{uuid.uuid4().hex}.webp"
    media_dir.mkdir(parents=True, exist_ok=True)
    image.save(media_dir / name, "WEBP", quality=85)
    return f"/media/{name}"
