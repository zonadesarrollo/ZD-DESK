#!/usr/bin/env python3
"""Generate macOS and Linux application icons from the original brand SVG."""

from pathlib import Path
import shutil
import struct
import subprocess
import tempfile
import xml.etree.ElementTree as ET


def main():
    root = Path(__file__).resolve().parent
    magick = shutil.which("magick")
    if not magick:
        raise SystemExit("ImageMagick (magick) is required to regenerate the icons.")
    source = root / "IconoZona.svg"
    if not source.is_file():
        raise SystemExit(f"Logo not found: {source}")

    ET.register_namespace("", "http://www.w3.org/2000/svg")
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    svg = ET.parse(source)
    element = svg.getroot()
    x, y, width, height = map(float, element.attrib["viewBox"].split())
    side = max(width, height) / 0.875
    element.set(
        "viewBox", f"{x + (width - side) / 2} {y + (height - side) / 2} {side} {side}"
    )
    element.set("width", "1024")
    element.set("height", "1024")

    with tempfile.TemporaryDirectory(dir=root) as temporary:
        directory = Path(temporary)
        scalable = directory / "scalable.svg"
        svg.write(scalable, encoding="utf-8", xml_declaration=True)
        images = {}
        for size in (32, 64, 128, 256, 512, 1024):
            image = directory / f"{size}.png"
            subprocess.run(
                [
                    magick,
                    "-background",
                    "none",
                    str(scalable),
                    "-resize",
                    f"{size}x{size}",
                    f"PNG32:{image}",
                ],
                check=True,
            )
            images[size] = image

        # Modern macOS ICNS entries contain PNGs; include standard and Retina sizes.
        entries = []
        for kind, size in (
            (b"ic07", 128),
            (b"ic08", 256),
            (b"ic09", 512),
            (b"ic10", 1024),
            (b"ic11", 32),
            (b"ic12", 64),
            (b"ic13", 256),
            (b"ic14", 512),
        ):
            png = images[size].read_bytes()
            entries.append(kind + struct.pack(">I", len(png) + 8) + png)
        payload = b"".join(entries)
        icns = root / "flutter/macos/Runner/AppIcon.icns"
        icns.write_bytes(b"icns" + struct.pack(">I", len(payload) + 8) + payload)
        print(f"Generated {icns.relative_to(root)}")

        for source_file, destination in (
            (images[1024], root / "res/mac-icon.png"),
            (images[32], root / "res/32x32.png"),
            (images[64], root / "res/64x64.png"),
            (images[128], root / "res/128x128.png"),
            (images[256], root / "res/128x128@2x.png"),
            (scalable, root / "res/scalable.svg"),
        ):
            shutil.copyfile(source_file, destination)
            print(f"Generated {destination.relative_to(root)}")


if __name__ == "__main__":
    main()
