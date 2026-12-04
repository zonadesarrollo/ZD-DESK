# ZD Desk branding

The original artwork is `IconoZona.svg` in the repository root. Generated assets
are committed with the application, not stored as GitHub Actions secrets.

## Regeneration

With Python 3 and ImageMagick (`magick`) installed, run from the repository root:

```sh
python3 prepare_windows_icons.py
python3 prepare_macos_linux_icons.py
python3 prepare_ui_branding.py
```

The last command generates the in-app logos, the square icon and its SVG
fallback, the Windows/Linux tray fallback, and macOS monochrome tray templates.
It does not change application code or the server configuration.

The original colors are `#5E82FF` and `#000D75`. The dark-theme logo replaces
the navy part with white. Theme colors live in `MyTheme` in
`flutter/lib/common.dart`; changing the artwork does not update those constants.
The shared Flutter theme and assets also affect mobile/web builds using them.

The current logo loader already selects `logo_light.png` or `logo_dark.png`
according to the active theme, falling back to `logo.png`. The tray loader
already uses `flutter/assets/icon.png` when it is packaged; macOS treats its
alpha silhouette as a template. Embedded tray resources cover the fallback.

## Preview and verification

Open `docs/branding-preview.html` to inspect the generated resources on light
and dark backgrounds. It is a static preview, not a Flutter application run.
The platform previews are `docs/windows-icon-preview.html` and
`docs/macos-linux-icon-preview.html`.

Flutter analysis, tests and native package builds still need to run in an
environment with the Flutter SDK and the platform build dependencies installed.
The package names, identifiers, upstream text, server settings and CI workflows
are outside this asset/color change.
