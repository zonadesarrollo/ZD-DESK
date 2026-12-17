#!/usr/bin/env python3
"""Generate every ZD Desk icon and logo from IconoZona.svg.

One design everywhere:
- app icon: the mark on a white rounded plate, so the navy part stays visible on dark
  taskbars, docks and panels (macOS uses Apple's 824/1024 grid, the rest fill more);
- macOS menu bar: a template silhouette (macOS recolors it);
- in-app logo: the mark plus the "ZD Desk" wordmark, navy text on light, white on dark.
"""

from pathlib import Path
import copy
import shutil
import struct
import subprocess
import tempfile
import xml.etree.ElementTree as ET

NAME = "ZD Desk"
NAVY = "#000D75"
FONT = "Open-Sans-SemiBold"
SVG_NS = "http://www.w3.org/2000/svg"


def main():
    root = Path(__file__).resolve().parent
    magick = shutil.which("magick")
    if not magick:
        raise SystemExit("ImageMagick (magick) is required.")
    ET.register_namespace("", SVG_NS)
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    mark = ET.parse(root / "IconoZona.svg").getroot()
    _, _, mark_w, mark_h = map(float, mark.attrib["viewBox"].split())

    def run(*args):
        subprocess.run([magick, *map(str, args)], check=True)

    def plate_svg(path, plate, radius, mark_height=None):
        """1024 canvas, centered white plate of side `plate`, mark centered on it."""
        svg = ET.Element(f"{{{SVG_NS}}}svg", width="1024", height="1024", viewBox="0 0 1024 1024")
        if plate:
            off = (1024 - plate) / 2
            ET.SubElement(svg, f"{{{SVG_NS}}}rect", x=str(off), y=str(off), width=str(plate),
                          height=str(plate), rx=str(radius), fill="#FFFFFF")
        h = mark_height or plate * 0.62
        w = h * mark_w / mark_h
        inner = copy.deepcopy(mark)
        # optical centering: the arrow's mass sits left of its bounding box
        inner.attrib.update(x=str((1024 - w) / 2 + h * 0.04), y=str((1024 - h) / 2),
                            width=str(w), height=str(h))
        svg.append(inner)
        ET.ElementTree(svg).write(path, encoding="utf-8", xml_declaration=True)
        return path

    def png(svg, size, dest):
        run("-background", "none", "-density", "300", svg, "-resize", f"{size}x{size}",
            f"PNG32:{dest}")
        return dest

    def out(dest):
        print(f"Generated {dest.relative_to(root)}")

    with tempfile.TemporaryDirectory(dir=root) as tmp:
        tmp = Path(tmp)
        app = plate_svg(tmp / "app.svg", 944, 208)       # Windows / Linux / in-app icon
        mac = plate_svg(tmp / "mac.svg", 824, 185)       # Apple icon grid
        bare = plate_svg(tmp / "bare.svg", 0, 0, 900)    # silhouette for the menu bar

        # Windows
        run("-background", "none", "-density", "300", app, "-resize", "256x256",
            "-define", "icon:auto-resize=256,128,64,48,32,24,16", tmp / "app.ico")
        for dest in (root / "res/icon.ico", root / "flutter/windows/runner/resources/app_icon.ico"):
            shutil.copyfile(tmp / "app.ico", dest), out(dest)
        run("-background", "none", "-density", "300", app, "-resize", "32x32",
            "-define", "icon:auto-resize=32,24,16", root / "res/tray-icon.ico")
        out(root / "res/tray-icon.ico")

        # Linux (and Tauri/Cargo bundle icons)
        for size, name in ((32, "32x32.png"), (64, "64x64.png"), (128, "128x128.png"),
                           (256, "128x128@2x.png")):
            out(png(app, size, root / "res" / name))
        shutil.copyfile(app, root / "res/scalable.svg"), out(root / "res/scalable.svg")
        out(png(app, 1024, root / "res/icon.png"))

        # macOS app icon
        out(png(mac, 1024, root / "res/mac-icon.png"))
        entries = []
        for kind, size in ((b"ic07", 128), (b"ic08", 256), (b"ic09", 512), (b"ic10", 1024),
                           (b"ic11", 32), (b"ic12", 64), (b"ic13", 256), (b"ic14", 512)):
            data = png(mac, size, tmp / f"mac{size}.png").read_bytes()
            entries.append(kind + struct.pack(">I", len(data) + 8) + data)
        payload = b"".join(entries)
        icns = root / "flutter/macos/Runner/AppIcon.icns"
        icns.write_bytes(b"icns" + struct.pack(">I", len(payload) + 8) + payload)
        out(icns)

        # macOS menu bar template (only alpha matters)
        for name, size in (("mac-tray-dark-x2.png", 60), ("mac-tray-light-x2.png", 48)):
            dest = root / "res" / name
            run("-background", "none", "-density", "300", bare, "-resize", f"{size}x{size}",
                "-fill", "black" if "dark" in name else "white", "-colorize", "100", f"PNG32:{dest}")
            out(dest)

        # In-app icon (tray on Linux/Windows loads assets/icon.png first)
        assets = root / "flutter/assets"
        shutil.copyfile(app, assets / "icon.svg"), out(assets / "icon.svg")
        out(png(app, 256, assets / "icon.png"))

        # In-app logo: mark + wordmark, shown at max 300x60 -> render 4x
        for variant, text in (("light", NAVY), ("dark", "#FFFFFF")):
            src = copy.deepcopy(mark)
            if variant == "dark":
                for el in src.iter():
                    if el.get("fill", "").lower() == NAVY.lower():
                        el.set("fill", "#FFFFFF")
            ET.ElementTree(src).write(tmp / "m.svg", encoding="utf-8", xml_declaration=True)
            dest = assets / f"logo_{variant}.png"
            run("-background", "none", "-density", "600", tmp / "m.svg", "-trim", "+repage",
                "-resize", "x200", f"PNG32:{tmp / 'mark.png'}")
            run("-background", "none", "-font", FONT, "-fill", text, "-pointsize", "170",
                f"label:{NAME}", "-trim", "+repage", f"PNG32:{tmp / 'text.png'}")
            run("-background", "none", tmp / "mark.png", "-size", "60x1", "xc:none",
                tmp / "text.png", "-gravity", "center", "+append", "-bordercolor", "none",
                "-border", "20", "-depth", "8", f"PNG32:{dest}")
            out(dest)
        shutil.copyfile(assets / "logo_light.png", assets / "logo.png"), out(assets / "logo.png")


if __name__ == "__main__":
    main()
