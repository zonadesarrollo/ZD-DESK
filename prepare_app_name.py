#!/usr/bin/env python3
"""Rename the RustDesk build to ZD Desk. Run by CI after hbb_common is fetched.

The runtime takes every path, service and binary name from APP_NAME, so the
packaging has to use the same internal name. It has no space because those names
end up unquoted in launchd/systemd shell commands. Only what is displayed
(Finder/Dock name, .exe properties, menu entries, window title on Linux) uses DISPLAY.

Kept on purpose: ORG "com.carriez" (the macOS install scripts hardcode it) and
the librustdesk library names (loaded by name from the runners).
"""

from pathlib import Path
import re

NAME = "ZDDesk"            # APP_NAME: paths, services, bundle, Windows exe
LOWER = NAME.lower()       # Linux binary, systemd unit, .desktop, URI scheme
DISPLAY = "ZD Desk"
BUNDLE_ID = "com.zonadesarrollo.zddesk"
COMPANY = "Zona Desarrollo"
COPYRIGHT = ("Copyright \u00a9 2026 Zona Desarrollo. Based on RustDesk, "
             "Copyright \u00a9 Purslane Tech Pte. Ltd. AGPL-3.0.")

root = Path(__file__).resolve().parent


def patch(path, *pairs, regex=False):
    p = root / path
    s = p.read_text(encoding="utf-8")
    for old, new in pairs:
        if regex:
            s, n = re.subn(old, new, s, flags=re.S)
        else:
            n = s.count(old)
            s = s.replace(old, new)
        if n == 0:
            raise SystemExit(f"{path}: pattern not found: {old!r}")
    p.write_text(s, encoding="utf-8")
    print(f"patched {path}")


def derive(src, dest, *pairs):
    s = (root / src).read_text(encoding="utf-8")
    for old, new in pairs:
        s = s.replace(old, new)
    (root / dest).write_text(s, encoding="utf-8")
    print(f"generated {dest}")


# Runtime name
patch("libs/hbb_common/src/config.rs",
      ('APP_NAME: RwLock<String> = RwLock::new("RustDesk".to_owned())',
       f'APP_NAME: RwLock<String> = RwLock::new("{NAME}".to_owned())'))

# macOS: /Applications/ZDDesk.app/Contents/MacOS/ZDDesk, shown as "ZD Desk"
patch("flutter/macos/Runner/Configs/AppInfo.xcconfig",
      ("PRODUCT_NAME = RustDesk", f"PRODUCT_NAME = {NAME}"),
      ("PRODUCT_BUNDLE_IDENTIFIER = com.carriez.flutterHbb", f"PRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID}"),
      (r"PRODUCT_COPYRIGHT = .*", f"PRODUCT_COPYRIGHT = {COPYRIGHT}"),
      regex=True)
patch("flutter/macos/Runner.xcodeproj/project.pbxproj",
      ("RustDesk.app", f"{NAME}.app"),
      ("PRODUCT_BUNDLE_IDENTIFIER = com.carriez.rustdesk;", f"PRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID};"))
patch("flutter/macos/Runner/Info.plist",
      (r"(<key>CFBundleName</key>\s*)<string>\$\(PRODUCT_NAME\)</string>",
       rf"\1<string>{DISPLAY}</string>\n\t<key>CFBundleDisplayName</key>\n\t<string>{DISPLAY}</string>"),
      (r"<string>rustdesk</string>", f"<string>{LOWER}</string>"),
      regex=True)
patch("build.py", ("RustDesk.app", f"{NAME}.app"))

# Windows: ZDDesk.exe; the installer extracts to and installs as APP_NAME
patch("flutter/windows/CMakeLists.txt", ('set(BINARY_NAME "rustdesk")', f'set(BINARY_NAME "{NAME}")'))
patch("flutter/windows/runner/Runner.rc",
      ('"FileDescription", "RustDesk Remote Desktop"', f'"FileDescription", "{DISPLAY}"'),
      ('"InternalName", "rustdesk"', f'"InternalName", "{NAME}"'),
      ('"OriginalFilename", "rustdesk.exe"', f'"OriginalFilename", "{NAME}.exe"'),
      ('"ProductName", "RustDesk"', f'"ProductName", "{DISPLAY}"'),
      ('"CompanyName", "Purslane Tech Pte. Ltd."', f'"CompanyName", "{COMPANY}"'),
      ('"LegalCopyright", "Copyright \u00a9 2026 Purslane Tech Pte. Ltd. All rights reserved."',
       f'"LegalCopyright", "{COPYRIGHT}"'))
patch("build.py", ("{flutter_build_dir_2}/rustdesk.exe", f"{{flutter_build_dir_2}}/{NAME}.exe"))

# Linux: /usr/bin/zddesk, zddesk.service, zddesk.desktop, package zddesk
patch("flutter/linux/CMakeLists.txt", ('set(BINARY_NAME "rustdesk")', f'set(BINARY_NAME "{LOWER}")'))
patch("flutter/linux/my_application.cc",
      ('gtk_icon_theme_load_icon(theme, "rustdesk"', f'gtk_icon_theme_load_icon(theme, "{LOWER}"'),
      ('_set_title(header_bar, "rustdesk")', f'_set_title(header_bar, "{DISPLAY}")'),
      ('gtk_window_set_title(window, "rustdesk")', f'gtk_window_set_title(window, "{DISPLAY}")'))
derive("res/rustdesk.service", f"res/{LOWER}.service",
       ("Description=RustDesk", f"Description={DISPLAY}"), ("rustdesk", LOWER))
for suffix in ("", "-link"):
    derive(f"res/rustdesk{suffix}.desktop", f"res/{LOWER}{suffix}.desktop",
           ("Name=RustDesk", f"Name={DISPLAY}"), ("rustdesk", LOWER))
for script in ("preinst", "postinst", "prerm", "postrm"):
    patch(f"res/DEBIAN/{script}", ("rustdesk", LOWER))
# Only inside build_flutter_deb: every path, unit, icon and output name
patch("build.py",
      (r"def build_flutter_deb\(.*?\n\n\n",
       lambda m: m.group(0).replace("rustdesk", LOWER)),
      regex=True)
patch("build.py",
      ("Package: rustdesk", f"Package: {LOWER}"),
      ("Description: A remote control software.", f"Description: {DISPLAY} remote desktop."))
