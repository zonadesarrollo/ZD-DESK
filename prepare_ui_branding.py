#!/usr/bin/env python3
"""Generate in-app logos and tray icons without changing application logic."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET


def main():
    root = Path(__file__).resolve().parent
    magick = shutil.which("magick")
    if not magick:
        raise SystemExit("ImageMagick (magick) is required to regenerate the branding.")
    source = root / "IconoZona.svg"
    if not source.is_file():
        raise SystemExit(f"Logo not found: {source}")

    ET.register_namespace("", "http://www.w3.org/2000/svg")
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    assets = root / "flutter/assets"

    def render(svg, size, destination, *options):
        subprocess.run(
            [
                magick,
                "-background",
                "none",
                "-density",
                "600",
                str(svg),
                "-resize",
                f"{size}x{size}",
                *options,
                "-depth",
                "8",
                str(destination),
            ],
            check=True,
        )
        print(f"Generated {destination.relative_to(root)}")

    with tempfile.TemporaryDirectory(dir=root) as temporary:
        directory = Path(temporary)
        render(source, 512, assets / "logo.png")
        shutil.copyfile(assets / "logo.png", assets / "logo_light.png")
        dark = ET.parse(source)
        for element in dark.iter():
            if element.get("fill", "").lower() == "#000d75":
                element.set("fill", "#ffffff")
        dark_source = directory / "dark.svg"
        dark.write(dark_source, encoding="utf-8", xml_declaration=True)
        render(dark_source, 512, assets / "logo_dark.png")

        square = ET.parse(source)
        element = square.getroot()
        x, y, width, height = map(float, element.attrib["viewBox"].split())
        side = max(width, height) / 0.875
        element.set(
            "viewBox",
            f"{x + (width - side) / 2} {y + (height - side) / 2} {side} {side}",
        )
        element.set("width", "256")
        element.set("height", "256")
        icon_svg = assets / "icon.svg"
        square.write(icon_svg, encoding="utf-8", xml_declaration=True)
        render(icon_svg, 256, assets / "icon.png")
        render(icon_svg, 32, root / "res/tray-icon.ico")
        for name, size, color in (
            ("mac-tray-dark-x2.png", 60, "black"),
            ("mac-tray-light-x2.png", 48, "white"),
        ):
            render(
                icon_svg, size, root / "res" / name, "-fill", color, "-colorize", "100"
            )


if __name__ == "__main__":
    main()
