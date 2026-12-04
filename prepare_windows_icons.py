#!/usr/bin/env python3
"""Generate Windows application icons from the original brand SVG."""

from pathlib import Path
import shutil
import subprocess
import tempfile


def main():
    root = Path(__file__).resolve().parent
    magick = shutil.which("magick")
    if not magick:
        raise SystemExit("ImageMagick (magick) is required to regenerate the icons.")
    source = root / "IconoZona.svg"
    if not source.is_file():
        raise SystemExit(f"Logo not found: {source}")

    with tempfile.TemporaryDirectory(dir=root) as temporary:
        icon = Path(temporary) / "icon.ico"
        subprocess.run(
            [
                magick,
                "-background",
                "none",
                "-density",
                "600",
                str(source),
                "-resize",
                "224x224",
                "-gravity",
                "center",
                "-extent",
                "256x256",
                "-define",
                "icon:auto-resize=256,128,64,48,32,24,16",
                str(icon),
            ],
            check=True,
        )
        for destination in (
            root / "res/icon.ico",
            root / "flutter/windows/runner/resources/app_icon.ico",
        ):
            shutil.copyfile(icon, destination)
            print(f"Generated {destination.relative_to(root)}")


if __name__ == "__main__":
    main()
