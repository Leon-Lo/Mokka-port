# Mokka for Linux

Build Mokka 0.6 with Qt 6 and VTK 9, as a Flatpak (all distributions) or natively (for development).

## Files in this folder

- `flatpak/io.github.Leon_Lo.Mokka.yml` - the Flatpak manifest (KDE runtime, builds VTK and Mokka)
- `io.github.Leon_Lo.Mokka.desktop` - the app menu entry
- `io.github.Leon_Lo.Mokka.mime.xml` - the file types (C3D, TRC, TRB, ANC, ANB, TDF)
- `io.github.Leon_Lo.Mokka.metainfo.xml` - the app description for software centers
- `icons/` - the app icon in 256 and 512 px (128 px is `Tools/Mokka/Resources/Images/Mokka_128.png`)
- `THIRD_PARTY_NOTICES.txt` - the licenses of the bundled libraries

`cmake --install` puts these files in the right places.

## Flatpak

### Requirements

- Flatpak with the Flathub remote (see [flatpak.org/setup](https://flatpak.org/setup/))
- The Flatpak builder and the KDE SDK:

```sh
flatpak install --user flathub org.flatpak.Builder org.kde.Sdk//6.11 org.kde.Platform//6.11
```

### Build and install

Run in the source folder:

```sh
flatpak run org.flatpak.Builder --user --install --force-clean --ccache --jobs=5 \
  build-flatpak Packaging/Linux/flatpak/io.github.Leon_Lo.Mokka.yml
```

The first build also builds VTK and takes some time; later builds reuse it.

`--jobs` limits how many files compile at the same time. Some VTK files need about 2 GB of memory each,
so use at most one job per 3 GB of free memory. Too many jobs can freeze the computer.
Start Mokka from the app menu, or with `flatpak run io.github.Leon_Lo.Mokka trial.c3d`.

The manifest builds the local source folder. A release build uses a git tag instead (see the comment in the manifest).

### Check

```sh
flatpak run --command=flatpak-builder-lint org.flatpak.Builder manifest Packaging/Linux/flatpak/io.github.Leon_Lo.Mokka.yml
flatpak run --command=appstreamcli org.flatpak.Builder validate Packaging/Linux/io.github.Leon_Lo.Mokka.metainfo.xml
```

## Make a release

Make a single-file bundle that users install with `flatpak install --user <file>`:

```sh
flatpak run org.flatpak.Builder --user --force-clean --ccache --jobs=5 --repo=repo \
  build-flatpak Packaging/Linux/flatpak/io.github.Leon_Lo.Mokka.yml
flatpak build-bundle --runtime-repo=https://dl.flathub.org/repo/flathub.flatpakrepo \
  repo Mokka-0.6-linux-x86_64.flatpak io.github.Leon_Lo.Mokka
```

`--runtime-repo` lets Flatpak install the KDE runtime from Flathub automatically.

Then publish it on GitHub:

1. Push all commits.
2. Open Releases > Draft a new release.
3. Make a new tag on `main`: `v0.6-2`, `v0.6-3`, ... One release holds the macOS and Linux files.
4. Attach `Mokka-0.6-linux-x86_64.flatpak` and the macOS `.dmg`, then publish.
5. Update both download links in the main [Readme.md](../../Readme.md).

## Native build (development)

Fedora:

```sh
sudo dnf install cmake ninja-build gcc-c++ vtk-devel vtk-qt qt6-qtbase-devel \
  qt6-qtmultimedia-devel qt6-qt5compat-devel qt6-qttools-devel qt6-qtsvg-devel
```

On other distributions, install the same: CMake, Ninja, a C++17 compiler, VTK 9 built with Qt 6, and Qt 6 Base, Multimedia, 5Compat, Tools and SVG.

Run in the source folder:

```sh
cmake -S . -B build-linux -G Ninja -DCMAKE_BUILD_TYPE=Release \
  -DBTK_USE_VISSUPPORT=ON -DBTK_USE_VTK=ON -DBUILD_TOOLS=ON \
  -DCMAKE_POLICY_VERSION_MINIMUM=3.5
ninja -C build-linux Mokka
build-linux/bin/Mokka trial.c3d
```

## Notes

- The app ID is `io.github.Leon_Lo.Mokka`. Settings are stored in `~/.var/app/io.github.Leon_Lo.Mokka` (Flatpak) or `~/.config` (native).
- The Flatpak can read and write your home folder, so Mokka finds videos next to the C3D files.
- The update check is off. Help opens the online documentation.
