#!/usr/bin/env python3
"""Recompress a Ren'Py game directory so an iOS IPA can fit GitHub Releases.

GitHub Release assets must be under 2 GiB. This game's pictures are already
about 3.5 GiB. The copy that goes into the IPA is recompressed to lossy WebP.
Pixel dimensions are never changed: Ren'Py draws an image at its pixel size, so
shrinking a 1920x1080 picture makes it sit in the corner and pulls focus_mask
hit targets off the art.

The WebP bytes are written back under the original file name and extension.
SDL_image identifies the format from the file header, which is what Ren'Py
uses to load these files. A file is replaced only when the new bytes are
smaller. The script edits files in place. Run it on the CI checkout, not on a
tree you want to commit.
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
# Leave headroom for the iOS runtime (executable, MetalANGLE, Python library).
DEFAULT_GAME_BUDGET = int(1.75 * 1024 * 1024 * 1024)
DEFAULT_QUALITIES = (90, 85, 80, 75, 70, 60)


def directory_size(root: Path) -> int:
    total = 0
    for dirpath, _dirnames, filenames in os.walk(root):
        for name in filenames:
            path = Path(dirpath) / name
            try:
                total += path.stat().st_size
            except OSError:
                continue
    return total


def has_alpha(image: Image.Image) -> bool:
    if image.mode in ("RGBA", "LA"):
        return image.getchannel("A").getextrema() != (255, 255)
    if image.mode == "P" and "transparency" in image.info:
        return image.convert("RGBA").getchannel("A").getextrema() != (255, 255)
    return False


def list_images(game: Path) -> list[Path]:
    found: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(game):
        # Ren'Py rebuilds this cache. Skipping it keeps the walk smaller.
        dirnames[:] = [name for name in dirnames if name != "cache"]
        for name in filenames:
            path = Path(dirpath) / name
            if path.suffix.lower() in IMAGE_SUFFIXES:
                found.append(path)
    return found


def recompress_file(task: tuple[str, int, str, bool]) -> tuple[str, int, int, str]:
    """Encode one image as WebP without changing its pixel size.

    Returns (path, old_size, new_size, status). status is "replaced",
    "kept", "skipped", or "error: ...".
    """
    path_str, quality, backup_root_str, keep_original = task
    path = Path(path_str)
    backup_root = Path(backup_root_str)
    try:
        current_size = path.stat().st_size
        # backup_root is this file's parent directory inside the original-bytes
        # stash, so the backup name can be the file name without colliding.
        backup = backup_root / path.name
        source = backup if backup.is_file() else path
        original_size = backup.stat().st_size if backup.is_file() else current_size

        with Image.open(source) as image:
            image.load()
            if getattr(image, "n_frames", 1) > 1:
                return (path_str, current_size, current_size, "skipped")
            pixel_size = image.size
            alpha = has_alpha(image)
            working = image.convert("RGBA" if alpha else "RGB")

        fd, raw_tmp = tempfile.mkstemp(prefix=".webp-", suffix=".webp", dir=path.parent)
        os.close(fd)
        tmp = Path(raw_tmp)
        try:
            save_kwargs: dict[str, object] = {
                "format": "WEBP",
                "quality": quality,
                "method": 4,
            }
            if alpha:
                save_kwargs["alpha_quality"] = 100
                save_kwargs["exact"] = True
            working.save(tmp, **save_kwargs)
            with Image.open(tmp) as check:
                check.load()
                if check.size != pixel_size:
                    raise RuntimeError(
                        f"encode changed pixel size from {pixel_size} to {check.size}"
                    )
                if alpha and not has_alpha(check):
                    raise RuntimeError("encode dropped the alpha channel")
            new_size = tmp.stat().st_size
            if new_size < original_size and new_size < current_size:
                if keep_original and not backup.is_file():
                    backup.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(path, backup)
                os.replace(tmp, path)
                return (path_str, current_size, new_size, "replaced")
            return (path_str, current_size, current_size, "kept")
        finally:
            if tmp.exists():
                tmp.unlink()
    except Exception as exc:  # noqa: BLE001 - the parent reports the path
        return (path_str, 0, 0, f"error: {exc}")


def backup_dir_for(backup_root: Path, game: Path, path: Path) -> Path:
    relative = path.relative_to(game)
    return backup_root / relative.parent


def process_tree(
    game: Path,
    images: list[Path],
    quality: int,
    backup_root: Path,
    keep_original: bool,
    workers: int,
) -> tuple[int, int]:
    tasks = [
        (
            str(path),
            quality,
            str(backup_dir_for(backup_root, game, path)),
            keep_original,
        )
        for path in images
    ]
    replaced = 0
    done = 0
    errors: list[str] = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(recompress_file, task) for task in tasks]
        for future in as_completed(futures):
            path_str, _old, _new, status = future.result()
            done += 1
            if status == "replaced":
                replaced += 1
            elif status.startswith("error:"):
                errors.append(f"{path_str}: {status.removeprefix('error: ')}")
            if done % 250 == 0 or done == len(tasks):
                print(
                    f"  quality {quality}: {done}/{len(tasks)} scanned, replaced {replaced}",
                    flush=True,
                )
    if errors:
        preview = "\n".join(errors[:12])
        raise RuntimeError(
            f"{len(errors)} image(s) could not be recompressed without resizing:\n{preview}"
        )
    return len(tasks), replaced


def parse_qualities(text: str) -> list[int]:
    qualities = []
    for part in text.split(","):
        part = part.strip()
        if not part:
            continue
        quality = int(part)
        if not 1 <= quality <= 100:
            raise argparse.ArgumentTypeError(f"quality {quality} is outside 1..100")
        qualities.append(quality)
    if not qualities:
        raise argparse.ArgumentTypeError("at least one quality is required")
    return qualities


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game", default="game", help="Path to the Ren'Py game directory")
    parser.add_argument(
        "--qualities",
        type=parse_qualities,
        default=list(DEFAULT_QUALITIES),
        help="Comma-separated WebP qualities, tried in order until the budget is met",
    )
    parser.add_argument(
        "--budget-bytes",
        type=int,
        default=DEFAULT_GAME_BUDGET,
        help="Fail if the game directory is still over this size after the last quality",
    )
    parser.add_argument("--workers", type=int, default=0, help="Process count (default: CPU count)")
    args = parser.parse_args()

    game = Path(args.game).resolve()
    if not game.is_dir():
        print(f"game directory not found: {game}", file=sys.stderr)
        return 1

    workers = args.workers or (os.cpu_count() or 4)
    workers = max(1, workers)
    before = directory_size(game)
    print(f"game directory starts at {before / 1024 / 1024:.1f} MiB")
    print("pixel dimensions are left unchanged; pictures are recompressed to WebP")

    images = list_images(game)
    print(f"found {len(images)} images", flush=True)
    backup_root = Path(tempfile.mkdtemp(prefix="ios-image-originals-"))
    try:
        for index, quality in enumerate(args.qualities):
            keep_original = index < len(args.qualities) - 1
            print(f"recompressing at WebP quality {quality}", flush=True)
            seen, replaced = process_tree(
                game, images, quality, backup_root, keep_original, workers
            )
            after = directory_size(game)
            print(
                f"quality {quality}: scanned {seen}, replaced {replaced}, "
                f"game directory is {after / 1024 / 1024:.1f} MiB",
                flush=True,
            )
            if after <= args.budget_bytes:
                print("game directory is inside the packaging budget")
                print("no image was resized")
                return 0
        after = directory_size(game)
        budget_mib = args.budget_bytes / 1024 / 1024
        print(
            "game directory is still over the budget at "
            f"{after / 1024 / 1024:.1f} MiB (budget {budget_mib:.1f} MiB) "
            f"after WebP qualities {', '.join(str(q) for q in args.qualities)}. "
            "Refusing to resize. The IPA step will refuse to upload a file GitHub cannot store.",
            file=sys.stderr,
        )
        return 2
    finally:
        shutil.rmtree(backup_root, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
