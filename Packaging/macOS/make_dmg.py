#!/usr/bin/env python3
"""Make a disk image (.dmg) of a self-contained Mokka.app.

Run it after fix_bundle.py. The script:

1. Finds the Homebrew package of each bundled library.
2. Copies the license files of these packages into the app
   (Contents/Resources/Licenses) and writes THIRD_PARTY_NOTICES.txt.
3. Signs the app again (ad-hoc signature).
4. Makes the disk image: the app, a link to /Applications and a background
   with an arrow. The licenses are inside the app.

Needs create-dmg (brew install create-dmg). It uses the Finder to place the
icons, so macOS may ask once for permission to control the Finder.

Usage: make_dmg.py [--image-only] path/to/Mokka.app path/to/output.dmg

--image-only skips steps 1 to 3. Use it to make a new disk image of an app
that already contains its licenses, for example the app of a release.
"""

import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.dirname(os.path.dirname(HERE))
CELLAR = "/opt/homebrew/Cellar"
LICENSE_PATTERNS = ["LICENSE*", "LICENCE*", "COPYING*", "Copyright*", "NOTICE*",
                    "*GPL*.txt", "COPYRIGHT*", "AUTHORS"]
# Standard texts for (L)GPL packages that do not install their license file.
LGPL3_TEXT = glob.glob(CELLAR + "/nettle/*/COPYING.LESSERv3")
GPL3_TEXT = glob.glob(CELLAR + "/coreutils/*/COPYING")


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def formula_of(name):
    """Return the Homebrew package that installs the library 'name', or None."""
    hits = glob.glob(os.path.join(CELLAR, "*", "*", "lib", name))
    hits += glob.glob(os.path.join(CELLAR, "*", "*", "Frameworks", name))
    if not hits:
        return None
    return os.path.relpath(hits[0], CELLAR).split(os.sep)[0]


def add_licenses(app):
    """Add the license files and notices to the app, then sign it (steps 1 to 3)."""
    fw_dir = os.path.join(app, "Contents", "Frameworks")
    lic_dir = os.path.join(app, "Contents", "Resources", "Licenses")
    shutil.rmtree(lic_dir, ignore_errors=True)
    os.makedirs(lic_dir)

    # 1. Homebrew package of each bundled library (plug-ins use the same packages).
    formulas, unknown = set(), []
    for name in sorted(os.listdir(fw_dir)):
        f = formula_of(name)
        if f:
            formulas.add(f)
        else:
            unknown.append(name)
    formulas.add("qtbase")  # The Qt plug-ins come from qtbase and qtmultimedia.
    formulas.add("qtmultimedia")
    info = json.loads(run("brew", "info", "--json=v2", *sorted(formulas)))["formulae"]

    # 2. License files and notices.
    shutil.copy(os.path.join(SOURCE, "Copyright.txt"), os.path.join(lic_dir, "Mokka-BTK-Copyright.txt"))
    lines = ["Third-party software in Mokka.app", "=" * 33, "",
             "Mokka and BTK: Copyright (c) 2009-2013 Arnaud Barre. BSD 3-Clause.",
             "See Licenses/Mokka-BTK-Copyright.txt.", "",
             "Mokka.app also contains these libraries, copied from Homebrew.",
             "Each library keeps its own license. The license files are in Licenses/<package>.", ""]
    missing = []
    for f in sorted(info, key=lambda x: x["name"]):
        name, lic = f["name"], f.get("license") or "see package"
        version = f["installed"][0]["version"] if f.get("installed") else f["versions"]["stable"]
        prefix = os.path.join(CELLAR, name, version)
        dst = os.path.join(lic_dir, name)
        os.makedirs(dst, exist_ok=True)
        copied = 0
        for pattern in LICENSE_PATTERNS:
            for src in glob.glob(os.path.join(prefix, pattern)):
                if os.path.isfile(src):
                    shutil.copy(src, dst)
                    copied += 1
        if copied == 0 and "GPL" in lic:
            for src in (LGPL3_TEXT if "LGPL" in lic else []) + GPL3_TEXT:
                shutil.copy(src, os.path.join(dst, os.path.basename(os.path.dirname(os.path.dirname(src)))
                                              + "-" + os.path.basename(src)))
                copied += 1
        if copied == 0:
            missing.append(name)
            os.rmdir(dst)
        lines.append("- %s %s: %s (%s)" % (name, version, lic, f.get("homepage", "")))
    lines += ["",
              "Qt is used under the LGPL 3. The Qt libraries are separate files in",
              "Mokka.app/Contents/Frameworks, so you can replace them with your own build.",
              "Qt source code: https://download.qt.io/official_releases/qt/",
              "Source code of this port: https://github.com/Leon-Lo/Mokka-port", ""]
    notices = "\n".join(lines)
    with open(os.path.join(lic_dir, "THIRD_PARTY_NOTICES.txt"), "w") as fh:
        fh.write(notices)

    # 3. Sign again: the app changed.
    run("codesign", "--force", "--deep", "--sign", "-", app)
    print("Packages: %d. Without a license file: %s" % (len(info), ", ".join(missing) or "none"))
    if unknown:
        print("Not found in Homebrew: %s" % ", ".join(unknown))


def make_image(app, dmg):
    """Make the disk image (step 4)."""
    # One background file with the normal and the Retina size.
    with tempfile.TemporaryDirectory() as tmp:
        stage = os.path.join(tmp, "stage")
        shutil.copytree(app, os.path.join(stage, "Mokka.app"), symlinks=True)
        background = os.path.join(tmp, "background.tiff")
        run("tiffutil", "-cathidpicheck", os.path.join(HERE, "dmg_background.png"),
            os.path.join(HERE, "dmg_background@2x.png"), "-out", background)
        if os.path.exists(dmg):
            os.remove(dmg)
        # The positions match the arrow in dmg_background.svg.
        subprocess.run(["create-dmg", "--volname", "Mokka",
                        "--volicon", os.path.join(app, "Contents", "Resources", "Mokka.icns"),
                        "--background", background,
                        "--window-pos", "200", "120", "--window-size", "600", "400",
                        "--icon-size", "128", "--text-size", "13",
                        "--icon", "Mokka.app", "150", "180", "--hide-extension", "Mokka.app",
                        "--app-drop-link", "450", "180",
                        "--filesystem", "HFS+", "--format", "UDZO", "--no-internet-enable",
                        dmg, stage], check=True)


def main(app, dmg, image_only):
    app = os.path.abspath(app)
    if not shutil.which("create-dmg"):
        sys.exit("create-dmg not found. Install it with: brew install create-dmg")
    if not image_only:
        add_licenses(app)
    elif not os.path.isfile(os.path.join(app, "Contents", "Resources", "Licenses", "THIRD_PARTY_NOTICES.txt")):
        sys.exit("The app contains no licenses. Run without --image-only.")
    run("codesign", "--verify", "--deep", "--strict", app)
    make_image(app, dmg)
    print("OK: %s" % dmg)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--image-only"]
    if len(args) != 2:
        sys.exit(__doc__)
    main(args[0], args[1], "--image-only" in sys.argv)
