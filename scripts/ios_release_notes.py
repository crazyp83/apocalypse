#!/usr/bin/env python3
"""Write the GitHub Release notes for an unsigned Apocalypse IPA."""

from __future__ import annotations

import argparse

ESIGN_SOURCE = "https://raw.githubusercontent.com/crazyp83/apocalypse/main/docs/esign.json"


def release_notes(version: str, bundle_id: str) -> str:
    return (
        f"Unsigned iOS build of Apocalypse {version}.\n"
        "\n"
        "Import this IPA into eSign and sign it with your own certificate before installing it. "
        "iOS will not launch this file until eSign has signed it.\n"
        "\n"
        f"Bundle ID: {bundle_id}\n"
        f"eSign source: {ESIGN_SOURCE}\n"
        "\n"
        "Pictures inside this IPA keep their repository pixel size and were recompressed "
        "so the file stays under GitHub's 2 GiB release limit. "
        "The game files in the repository are unchanged.\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--bundle-id", required=True)
    args = parser.parse_args()
    print(release_notes(args.version, args.bundle_id), end="")


if __name__ == "__main__":
    main()
