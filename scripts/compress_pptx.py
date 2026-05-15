"""Compress images in PPTX by directly operating on the ZIP structure."""
import zipfile
import os
import io
import argparse
from pathlib import Path
from PIL import Image

IMG_EXTS = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tiff", ".webp"}


def compress_image(data: bytes, ext: str, quality: int, max_width: int) -> tuple[bytes, bool]:
    """Compress a single image. Returns (data, was_compressed)."""
    img = Image.open(io.BytesIO(data))
    w, h = img.size

    # Skip very small images — not worth the risk of making them larger
    if w <= 200 and h <= 200 and len(data) < 20480:  # <20KB
        return data, False

    rgb = img.convert("RGB")

    # Downscale oversized images
    if w > max_width:
        ratio = max_width / w
        rgb = rgb.resize((max_width, int(h * ratio)), Image.LANCZOS)

    out = io.BytesIO()
    fmt = "JPEG" if ext in (".jpg", ".jpeg") else "PNG"
    if fmt == "JPEG":
        rgb.save(out, format="JPEG", quality=quality, optimize=True)
    else:
        rgb.save(out, format="PNG", optimize=True)

    compressed = out.getvalue()
    # Only use compressed version if it's actually smaller
    if len(compressed) < len(data):
        return compressed, True
    return data, False


def main():
    parser = argparse.ArgumentParser(description="Compress images in PPTX files")
    parser.add_argument("input", help="Path to input PPTX file")
    parser.add_argument("-o", "--output", help="Output path (default: <input>_compressed.pptx)")
    parser.add_argument("-q", "--quality", type=int, default=85, help="JPEG quality 1-100 (default: 85)")
    parser.add_argument("-w", "--max-width", type=int, default=1920, help="Max image width in px (default: 1920)")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be compressed without writing")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: file not found: {args.input}")
        return 1

    output_path = Path(args.output) if args.output else input_path.parent / f"{input_path.stem}_compressed.pptx"

    total_orig = 0
    total_new = 0
    compressed_count = 0

    with zipfile.ZipFile(input_path, "r") as zin:
        items = zin.infolist()

        if args.dry_run:
            for item in items:
                ext = Path(item.filename).suffix.lower()
                if ext in IMG_EXTS and item.filename.startswith("ppt/media/"):
                    size_kb = item.file_size / 1024
                    print(f"  {item.filename}: {size_kb:.0f}KB")
            return 0

        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in items:
                data = zin.read(item.filename)
                ext = Path(item.filename).suffix.lower()

                if ext in IMG_EXTS and item.filename.startswith("ppt/media/"):
                    compressed, changed = compress_image(data, ext, args.quality, args.max_width)
                    if changed:
                        orig_kb = len(data) / 1024
                        new_kb = len(compressed) / 1024
                        pct = (1 - new_kb / orig_kb) * 100
                        print(f"  {item.filename}: {orig_kb:.0f}KB → {new_kb:.0f}KB ({pct:.0f}%)")
                        total_orig += len(data)
                        total_new += len(compressed)
                        compressed_count += 1
                        data = compressed
                    total_orig += len(data)
                    total_new += len(data)
                else:
                    total_orig += len(data)
                    total_new += len(data)

                zout.writestr(item, data)

    orig_mb = os.path.getsize(input_path) / 1024 / 1024
    new_mb = os.path.getsize(output_path) / 1024 / 1024
    saved = orig_mb - new_mb
    print(f"\n{orig_mb:.1f}MB → {new_mb:.1f}MB (saved {saved:.1f}MB, {compressed_count} images compressed)")
    print(f"Output: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
