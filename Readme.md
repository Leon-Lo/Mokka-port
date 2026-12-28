# Mokka for macOS and Linux: C3D motion capture viewer

Open, view and edit C3D files on a Mac with Apple Silicon or on Linux.
This is Mokka 0.6, the motion capture viewer and editor from the Biomechanical ToolKit (BTK), ported to current systems.

Mokka shows and edits motion capture data for biomechanics and gait analysis: markers, analog channels (such as EMG), force plates, events and video.
It reads C3D and other formats from Vicon, Motion Analysis, BTS, Codamotion, AMTI and Delsys.

This is an unofficial port of the original Mokka. It uses Qt 6, VTK 9 and Qt Multimedia.

![Mokka with a C3D gait file: 3D marker view, marker and EMG charts, and event timeline](Documentation/Mokka/images/linux/main.png)

*Screenshot of the original Mokka on Linux (2012). The port has the same layout, but looks slightly different.*

## Download

| Platform | Download | Requirements |
|---|---|---|
| macOS | [Mokka-0.6-macOS-arm64.dmg](https://github.com/Leon-Lo/Mokka-port/releases/download/v0.6-1/Mokka-0.6-macOS-arm64.dmg) | Mac with Apple Silicon (M1 or later) |
| Linux | [Mokka-0.6-linux-x86_64.flatpak](https://github.com/Leon-Lo/Mokka-port/releases/download/v0.6-1/Mokka-0.6-linux-x86_64.flatpak) | 64-bit PC (x86_64), any distribution with Flatpak |

All versions and release notes: [Releases](https://github.com/Leon-Lo/Mokka-port/releases).

## Install

### macOS

1. Open the `.dmg` and drag `Mokka.app` into Applications.
2. The first start is blocked, because the app is not notarized.
   Try to open it once, then go to System Settings > Privacy & Security, scroll down and click Open Anyway.

### Linux

Flatpak is preinstalled on Fedora, Linux Mint, Pop!_OS and others.
On other distributions, see [flatpak.org/setup](https://flatpak.org/setup/).

1. Add Flathub once. Mokka needs the KDE runtime from it:
   ```sh
   flatpak remote-add --if-not-exists --user flathub https://dl.flathub.org/repo/flathub.flatpakrepo
   ```
2. Install the downloaded file:
   ```sh
   flatpak install --user Mokka-0.6-linux-x86_64.flatpak
   ```
3. Start Mokka from the app menu, double-click a C3D file, or run `flatpak run io.github.Leon_Lo.Mokka`.

Uninstall: `flatpak uninstall io.github.Leon_Lo.Mokka`

## Use

- Open a file with File > Open, or drag it onto the window.
- Help: [Mokka documentation](https://biomechanical-toolkit.github.io/docs/Mokka/index.html) (also under Help in the app).

## Build from source

- macOS: [Packaging/macOS/README.md](Packaging/macOS/README.md)
- Linux (native build and Flatpak): [Packaging/Linux/README.md](Packaging/Linux/README.md)

## Differences from Mokka 0.6

- The video player uses Qt Multimedia instead of Phonon.
- The update check is off. Its server (Google Code) does not exist anymore.
- Help opens the online documentation.

## What is in this repository

- `Tools/Mokka` - the Mokka app
- `Code` - the BTK libraries that Mokka uses (file formats, filters, 3D and charts)
- `Utilities` - bundled third-party libraries (Open3DMotion, Eigen, pugixml, zlib, ...)
- `Packaging/macOS`, `Packaging/Linux` - build guides and packaging files

## Original project

- Mokka and BTK: Arnaud Barré, 2009-2013
- Source: <https://github.com/Biomechanical-ToolKit/BTKCore> (Mokka was removed from it in 2014)
- Documentation: <https://biomechanical-toolkit.github.io/docs/Mokka/index.html>

This port is not made or endorsed by the original authors.

## AI-coded

The port is largely AI-coded with Claude (Anthropic).
A person tested the app, but did not review all code changes line by line.

## No warranty

This is a hobby port, provided as is.
It may contain bugs, and it has had no full code review.
Use it at your own risk. The authors are not liable for any damage or data loss.
Always check results against your original data before you use them in research.

## License

BSD 3-Clause. See [Copyright.txt](Copyright.txt).
The bundled libraries have their own permissive licenses; the apps include all license texts.
