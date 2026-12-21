"""Optimise the static hero images without changing their pixel dimensions.

Usage: python scripts/optimize_images.py
"""

from pathlib import Path

from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
HERO_DIR = ROOT / "static" / "img" / "hero"
MAX_KB = 195
TARGET_BYTES = MAX_KB * 1024


def _fit_jpeg(image, path):
    quality = 88
    while quality >= 35:
        image.save(path, "JPEG", quality=quality, optimize=True, progressive=True, subsampling=2)
        if path.stat().st_size <= TARGET_BYTES:
            return quality
        quality -= 5
    return quality + 5


def _fit_webp(image, path):
    quality = 85
    while quality >= 45:
        image.save(path, "WEBP", quality=quality, method=6)
        if path.stat().st_size <= TARGET_BYTES:
            return quality
        quality -= 5
    return quality + 5


def optimise_hero_images():
    HERO_DIR.mkdir(parents=True, exist_ok=True)
    for path in sorted(HERO_DIR.glob("hero-*.jpg")):
        with Image.open(path) as source:
            image = source.convert("RGB")

        original = path.stat().st_size
        jpeg_quality = _fit_jpeg(image, path)

        webp_path = path.with_suffix(".webp")
        webp_quality = _fit_webp(image, webp_path)

        blur = image.copy()
        blur.thumbnail((32, 32))
        blur = blur.filter(ImageFilter.GaussianBlur(1))
        blur_path = path.with_name(f"{path.stem}-blur.webp")
        blur.save(blur_path, "WEBP", quality=40)

        print(
            f"{path.name}: {original / 1024:.0f}KB -> {path.stat().st_size / 1024:.0f}KB "
            f"(JPEG q{jpeg_quality}) | {webp_path.name}: "
            f"{webp_path.stat().st_size / 1024:.0f}KB (WebP q{webp_quality}) | "
            f"{blur_path.name}: {blur_path.stat().st_size / 1024:.1f}KB"
        )


if __name__ == "__main__":
    optimise_hero_images()
