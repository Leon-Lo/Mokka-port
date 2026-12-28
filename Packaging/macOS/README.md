# Mokka for macOS (Apple Silicon)

Build Mokka 0.6 as a native arm64 app with Qt 6 and VTK 9.

## Requirements

- A Mac with Apple Silicon and macOS 27 or later
- Xcode Command Line Tools: `xcode-select --install`
- Homebrew packages:

```sh
brew install cmake ninja vtk qtbase qtmultimedia qt5compat qttools qtsvg
```

Use the Homebrew `cmake` (`/opt/homebrew/bin/cmake`). Qt 6 needs CMake 3.25 or later.

## Build

Put the source in a folder `source`, with the build next to it:

```sh
mkdir mokka && cd mokka
git clone https://github.com/Leon-Lo/Mokka-port.git source
```

Run these commands in `mokka`:

```sh
/opt/homebrew/bin/cmake -S source -B build -G Ninja \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_PREFIX_PATH=/opt/homebrew \
  -DBTK_USE_VISSUPPORT=ON -DBTK_USE_VTK=ON -DBUILD_TOOLS=ON \
  -DCMAKE_POLICY_VERSION_MINIMUM=3.5
ninja -C build Mokka
```

The app is `build/bin/Mokka.app`.
It runs only on this Mac, because it uses the Homebrew libraries.

## Make a self-contained app

Copy the app, add Qt with `macdeployqt`, then add the VTK libraries:

```sh
rm -rf dist && mkdir dist
cp -R build/bin/Mokka.app dist/
/opt/homebrew/bin/macdeployqt dist/Mokka.app -always-overwrite
python3 source/Packaging/macOS/fix_bundle.py dist/Mokka.app
```

The script prints `OK` when no library comes from Homebrew.
The app is `dist/Mokka.app` (about 160 MB).
`macdeployqt` prints errors about QtSvg and the signature. The script fixes both.

## Make a release

Make a disk image of the self-contained app:

```sh
python3 source/Packaging/macOS/make_dmg.py dist/Mokka.app dist/Mokka-0.6-macOS-arm64.dmg
```

- The script adds the license files of all bundled libraries to the app.
- The disk image holds the app, a link to Applications, install notes and the licenses.
- The script prints `OK` and the packages without a license file. This list must be `none`.

Then publish it on GitHub:

1. Push all commits.
2. Open Releases > Draft a new release.
3. Make a new tag on `main`: `v0.6-2`, `v0.6-3`, ... One release holds the macOS and Linux files.
4. Attach the `.dmg` and the Linux `.flatpak`, then publish.
5. Update both download links in the main [Readme.md](../../Readme.md).

## Open the app

- Double-click `Mokka.app`, then use File > Open or drag a C3D file onto the window.
- From the terminal: `open -a dist/Mokka.app trial.c3d`

The app has an ad-hoc signature only. It is not notarized.
On another Mac, macOS blocks the first start.
Right-click the app, select Open, then Open again.

## Differences from Mokka 0.6

- The video player uses Qt Multimedia.
- The update check is off. Its server (Google Code) does not exist anymore.
- Help opens the online help: <https://biomechanical-toolkit.github.io/docs/Mokka/index.html>
- Charts use normal resolution on Retina screens. The 3D view uses full Retina resolution.
