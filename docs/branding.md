# ZD Desk branding

The original artwork is `IconoZona.svg` in the repository root. Generated assets
are committed with the application, not stored as GitHub Actions secrets.

## Regeneration

With Python 3, ImageMagick (`magick`) with librsvg and the Open Sans SemiBold font
installed, run from the repository root:

```sh
python3 prepare_branding.py
```

It generates every icon and logo from `IconoZona.svg` with one design:

| Use | Look | Files |
|---|---|---|
| App icon (Windows, Linux, in-app) | Mark on a white rounded plate | `res/icon.ico`, `flutter/windows/runner/resources/app_icon.ico`, `res/{32x32,64x64,128x128,128x128@2x,icon}.png`, `res/scalable.svg`, `flutter/assets/icon.{png,svg}` |
| App icon (macOS) | Same plate on Apple's 824/1024 grid | `flutter/macos/Runner/AppIcon.icns`, `res/mac-icon.png` |
| Tray (Windows/Linux) | Same plate | `res/tray-icon.ico`, `flutter/assets/icon.png` |
| Menu bar (macOS) | Template silhouette | `res/mac-tray-{dark,light}-x2.png` |
| In-app logo | Mark + "ZD Desk" wordmark | `flutter/assets/logo{,_light,_dark}.png` |

The white plate keeps the navy part of the mark visible on dark taskbars and docks.

The original colors are `#5E82FF` and `#000D75`. The dark-theme logo replaces
the navy part with white. Theme colors live in `MyTheme` in
`flutter/lib/common.dart`; changing the artwork does not update those constants.

Android launcher icons (`flutter/android/.../mipmap-*`) and the README images
(`res/logo.svg`, `res/logo-header.svg`, `res/design.svg`) are not generated:
Android is not a release target and the README images are not shipped.

## Preview and verification

Open `docs/branding-preview.html` to inspect the generated resources on light
and dark backgrounds. It is a static preview, not a Flutter application run.
The platform previews are `docs/windows-icon-preview.html` and
`docs/macos-linux-icon-preview.html`.

Flutter analysis, tests and native package builds still need to run in an
environment with the Flutter SDK and the platform build dependencies installed.
The package names, identifiers, upstream text, server settings and CI workflows
are outside this asset/color change.

## App name

`prepare_app_name.py` renames the build in CI, right after `hbb_common` is fetched.
The internal name is `ZDDesk` (no space: the runtime builds launchd/systemd shell
commands, paths and binary names from it); only displayed names use `ZD Desk`.

| Platform | Installed as | Shown as |
|---|---|---|
| Windows | `ZDDesk.exe`, installed under the `ZDDesk` name | `ZD Desk` in the file properties |
| macOS | `/Applications/ZDDesk.app`, bundle id `com.zonadesarrollo.zddesk` | `ZD Desk` in Finder, Dock and menu bar |
| Linux | `/usr/bin/zddesk`, `zddesk.service`, package `zddesk` | `ZD Desk` in the app menu and window title |

UI texts replace "RustDesk" with the app name at runtime, so they read `ZDDesk`.
A name other than "RustDesk" also turns off the stock RustDesk update check.
The script edits tracked files, so run it only in CI (locally, discard its edits with git afterwards).
