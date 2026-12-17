<p align="center"><img src="flutter/assets/logo_light.png" alt="ZD Desk" height="60"></p>

# ZD Desk

Cliente de escritorio remoto de Zona Desarrollo, conectado a nuestro propio
servidor de ID/relay. Es una versión modificada de
[RustDesk](https://github.com/rustdesk/rustdesk); no está afiliada ni respaldada
por el proyecto RustDesk.

## Descargas

Las versiones se publican en [Releases](../../releases), compiladas por
[GitHub Actions](.github/workflows/build.yml) a partir de un tag `v*`:

| Plataforma | Archivo |
|---|---|
| Windows x64 | `zd-desk-windows-x64-install.exe` |
| macOS (Apple Silicon) | `zd-desk-macos-arm64.dmg` |
| Linux x64 | `zd-desk-linux-x64.deb`, `zd-desk-x86_64.AppImage` |

Los binarios no están firmados. En macOS, la primera vez hay que abrir la app con
clic derecho → Abrir, o desde Ajustes → Privacidad y seguridad → Abrir igualmente.

## Compilación

El workflow compila las tres plataformas y aplica en tiempo de build:

- el servidor y su clave pública, desde los secrets del repositorio `ID_SERVER`,
  `RELAY_SERVER`, `SERVER_PUBLIC_KEY` y `API_SERVER` (opcional);
- el nombre de la app, con [`prepare_app_name.py`](prepare_app_name.py).

`libs/hbb_common` es un submódulo fijado a un commit de
[rustdesk/hbb_common](https://github.com/rustdesk/hbb_common). Para clonar:

```sh
git clone --recursive https://github.com/zonadesarrollo/ZD-DESK.git
```

Los pasos de compilación manual son los de RustDesk; ver su
[README](https://github.com/rustdesk/rustdesk#raw-steps-to-build).

Iconos y logos: [docs/branding.md](docs/branding.md).

## Licencia

ZD Desk y RustDesk se distribuyen bajo la
[GNU Affero General Public License v3.0](LICENCE). Este repositorio contiene el
código fuente completo de cada versión publicada. Las modificaciones respecto a
RustDesk están descritas en [NOTICE](NOTICE) y en el historial de git.

> **Uso responsable:** usa ZD Desk solo para acceder a equipos con permiso de su
> propietario o usuario.
