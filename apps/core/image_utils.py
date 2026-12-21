"""Server-side image compression that keeps the original pixel dimensions."""

from io import BytesIO

from PIL import Image

from django.core.files.base import ContentFile

JPEG_EXTENSIONS = (".jpg", ".jpeg")


def _extension_for(image_format):
    return {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}.get(image_format, ".jpg")


def compress_image_file(upload, max_kb=500, allow_download=True, prefer_webp=False):
    """Compress an uploaded image to ``max_kb`` without resizing it.

    The file format is kept for downloadable images (JPG/PNG). Other images may
    become WebP, which is much smaller, when ``prefer_webp`` is set.
    """
    if not upload:
        return upload

    limit = max(1, int(max_kb)) * 1024
    try:
        upload.seek(0)
        image = Image.open(upload)
        image.load()
    except Exception:
        return upload

    original_format = (image.format or "JPEG").upper()
    if original_format not in ("JPEG", "PNG", "WEBP"):
        original_format = "JPEG"

    use_webp = prefer_webp and not allow_download and original_format != "PNG"
    target_format = "WEBP" if use_webp else original_format

    if target_format == "JPEG" and image.mode not in ("RGB", "L"):
        image = image.convert("RGB")
    elif target_format == "WEBP" and image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGB")

    best = None
    if target_format == "PNG":
        buffer = BytesIO()
        image.save(buffer, "PNG", optimize=True)
        best = buffer.getvalue()
    else:
        qualities = range(92, 49, -5) if target_format == "JPEG" else range(90, 49, -5)
        for quality in qualities:
            buffer = BytesIO()
            if target_format == "JPEG":
                image.save(
                    buffer, "JPEG", quality=quality, optimize=True, progressive=True
                )
            else:
                image.save(buffer, "WEBP", quality=quality, method=6)
            data = buffer.getvalue()
            best = data
            if len(data) <= limit:
                break

    if not best:
        return upload

    original_size = getattr(upload, "size", None) or 0
    if original_size and len(best) >= original_size and target_format == original_format:
        upload.seek(0)
        return upload

    name = getattr(upload, "name", "image")
    stem = name.rsplit("/", 1)[-1].rsplit(".", 1)[0]
    content = ContentFile(best, name=f"{stem}{_extension_for(target_format)}")
    content.size = len(best)
    return content
