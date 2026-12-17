#!/usr/bin/env python3
"""Fail if pictures inside an IPA were resized away from the repository.

Ren'Py draws an image at its pixel size. gui/main_menu.png, the menu overlays,
the textbox, and the full-screen Icons hit masks have to stay the size stored
in git. Recompression may change the bytes. It must not change the pixel size,
and it must not drop an alpha channel the repository image has.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import zipfile
from io import BytesIO
from pathlib import Path

from PIL import Image

Image.MAX_IMAGE_PIXELS = None

FIXED_PATHS = (
    "gui/main_menu.png",
    "gui/overlay/main_menu.png",
    "gui/textbox.png",
)


def git_bytes(repo: Path, git_path: str) -> bytes:
    result = subprocess.run(
        ["git", "-C", str(repo), "show", f"HEAD:{git_path}"],
        check=False,
        capture_output=True,
    )
    if result.returncode != 0:
        message = result.stderr.decode("utf-8", "replace").strip()
        raise RuntimeError(f"git show HEAD:{git_path} failed: {message}")
    return result.stdout


def git_icon_paths(repo: Path) -> list[str]:
    result = subprocess.run(
        ["git", "-C", str(repo), "ls-tree", "-r", "--name-only", "HEAD", "--", "game/images/Icons"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        message = result.stderr.strip()
        raise RuntimeError(f"git ls-tree for images/Icons failed: {message}")
    paths = []
    for line in result.stdout.splitlines():
        name = Path(line).name
        if name.lower().endswith("idle.png"):
            paths.append(line.removeprefix("game/"))
    return sorted(paths)


def image_info(data: bytes, label: str) -> tuple[tuple[int, int], bool]:
    try:
        with Image.open(BytesIO(data)) as image:
            image.load()
            size = image.size
            if image.mode in ("RGBA", "LA"):
                alpha = image.getchannel("A").getextrema() != (255, 255)
            elif image.mode == "P" and "transparency" in image.info:
                alpha = image.convert("RGBA").getchannel("A").getextrema() != (255, 255)
            else:
                alpha = False
            return size, alpha
    except Exception as exc:  # noqa: BLE001 - the caller names the file
        raise RuntimeError(f"could not read {label}: {exc}") from exc


def find_in_zip(archive: zipfile.ZipFile, relative: str) -> bytes:
    suffix = "/" + relative.replace("\\", "/").lstrip("/")
    matches = [
        info
        for info in archive.infolist()
        if not info.is_dir() and info.filename.replace("\\", "/").rstrip("/").endswith(suffix)
    ]
    if not matches:
        raise RuntimeError(f"{relative} is missing from the IPA")
    if len(matches) > 1:
        # Prefer the copy that lives under a game directory.
        preferred = [info for info in matches if "/game/" in f"/{info.filename}"]
        matches = preferred or matches
    if len(matches) > 1:
        names = ", ".join(info.filename for info in matches[:6])
        raise RuntimeError(f"{relative} appears more than once in the IPA: {names}")
    return archive.read(matches[0])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ipa", required=True, help="Path to the unsigned IPA")
    parser.add_argument("--repo", default=".", help="Git checkout whose HEAD holds the original art")
    args = parser.parse_args()

    repo = Path(args.repo).resolve()
    ipa = Path(args.ipa)
    if not ipa.is_file():
        print(f"IPA not found: {ipa}", file=sys.stderr)
        return 1
    if not (repo / ".git").exists() and not (repo / ".git").is_file():
        print(f"not a git checkout, so the repository pixel sizes are unavailable: {repo}", file=sys.stderr)
        return 1

    relatives = list(FIXED_PATHS)
    icons = git_icon_paths(repo)
    if not icons:
        print("repository has no game/images/Icons/*idle.png files", file=sys.stderr)
        return 1
    relatives.extend(icons)
    print(f"comparing {len(relatives)} images ({len(icons)} Icons idle masks)")

    failures: list[str] = []
    with zipfile.ZipFile(ipa) as archive:
        for relative in relatives:
            git_path = f"game/{relative}"
            try:
                repo_data = git_bytes(repo, git_path)
                ipa_data = find_in_zip(archive, relative)
                repo_size, repo_alpha = image_info(repo_data, f"repository {git_path}")
                ipa_size, ipa_alpha = image_info(ipa_data, f"IPA {relative}")
            except RuntimeError as exc:
                failures.append(str(exc))
                continue
            if repo_size != ipa_size:
                failures.append(
                    f"{relative} is {ipa_size[0]}x{ipa_size[1]} in the IPA "
                    f"and {repo_size[0]}x{repo_size[1]} in the repository"
                )
            elif repo_alpha and not ipa_alpha:
                failures.append(f"{relative} lost its alpha channel inside the IPA")
            else:
                print(f"  ok {relative} {repo_size[0]}x{repo_size[1]}", flush=True)

    if failures:
        print(f"{len(failures)} image check(s) failed:", file=sys.stderr)
        for failure in failures:
            print(f"  {failure}", file=sys.stderr)
        return 1
    print("IPA image pixel sizes match the repository")
    return 0


if __name__ == "__main__":
    sys.exit(main())
