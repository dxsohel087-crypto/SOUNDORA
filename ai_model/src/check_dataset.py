"""Check SOUNDORA image-caption pairs before training.

Expected layout:
  ai_model/dataset/train/image_0001.png
  ai_model/dataset/train/image_0001.txt
  ai_model/dataset/validation/image_1001.png
  ai_model/dataset/validation/image_1001.txt

This utility checks files only. It does not train or generate images.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SPLITS = ("train", "validation")
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}


def check_split(split_name: str) -> tuple[int, int]:
    folder = ROOT / "dataset" / split_name
    if not folder.exists():
        print(f"[MISSING] {folder}")
        return 0, 1

    images = sorted(
        path for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
    )
    errors = 0

    for image_path in images:
        caption_path = image_path.with_suffix(".txt")
        if not caption_path.exists():
            print(f"[ERROR] Missing caption: {caption_path.name}")
            errors += 1
            continue

        caption = caption_path.read_text(encoding="utf-8").strip()
        if not caption:
            print(f"[ERROR] Empty caption: {caption_path.name}")
            errors += 1
            continue

        try:
            with Image.open(image_path) as image:
                image.verify()
        except Exception as exc:
            print(f"[ERROR] Invalid image {image_path.name}: {exc}")
            errors += 1

    print(f"[{split_name}] images={len(images)}, errors={errors}")
    return len(images), errors


def main() -> None:
    total_images = 0
    total_errors = 0

    for split in SPLITS:
        images, errors = check_split(split)
        total_images += images
        total_errors += errors

    print(f"\nTOTAL images={total_images}, errors={total_errors}")
    if total_images == 0:
        print("No dataset found yet. Add permitted image-caption pairs first.")
    elif total_errors == 0:
        print("Dataset structure check passed.")


if __name__ == "__main__":
    main()
