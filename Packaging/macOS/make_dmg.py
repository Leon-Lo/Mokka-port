#!/usr/bin/env python3
"""Make a disk image (.dmg) of a self-contained Mokka.app.

Run it after fix_bundle.py. The script:

1. Finds the Homebrew package of each bundled library.
2. Copies the license files of these packages into the app
   (Contents/Resources/Licenses) and writes THIRD_PARTY_NOTICES.txt.
3. Signs the app again (ad-hoc signature).
4. Makes the disk image with the app, a link to /Applications,
   the license files and short install notes.

Usage: make_dmg.py path/to/Mokka.app path/to/output.dmg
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

INSTALL_NOTES = """Mokka for macOS (Apple Silicon)
================================

Install
- Drag Mokka.app onto the Applications folder.
- First start: right-click Mokka.app, select Open, then Open again.
  The app has no Apple notarization, so macOS asks once.

Requirements
- A Mac with Apple Silicon (M1 or later)
- macOS 27 or later

No warranty
This is a hobby port, provided as is. It may contain bugs, and it has
had no full code review. Use it at your own risk. Always check results
against your original data before you use them in research.

Licenses
Mokka and BTK: BSD 3-Clause (see Licenses/Mokka-BTK-Copyright.txt).
The other libraries and their licenses: see THIRD_PARTY_NOTICES.txt.
"""


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def formula_of(name):
    """Return the Homebrew package that installs the library 'name', or None."""
    hits = glob.glob(os.path.join(CELLAR, "*", "*", "lib", name))
    hits += glob.glob(os.path.join(CELLAR, "*", "*", "Frameworks", name))
    if not hits:
        return None
    return os.path.relpath(hits[0], CELLAR).split(os.sep)[0]


def main(app, dmg):
    app = os.path.abspath(app)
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
    run("codesign", "--verify", "--deep", "--strict", app)

    # 4. Disk image.
    with tempfile.TemporaryDirectory() as stage:
        shutil.copytree(app, os.path.join(stage, "Mokka.app"), symlinks=True)
        os.symlink("/Applications", os.path.join(stage, "Applications"))
        shutil.copytree(lic_dir, os.path.join(stage, "Licenses"))
        shutil.copy(os.path.join(lic_dir, "THIRD_PARTY_NOTICES.txt"), stage)
        with open(os.path.join(stage, "Read Me.txt"), "w") as fh:
            fh.write(INSTALL_NOTES)
        if os.path.exists(dmg):
            os.remove(dmg)
        run("hdiutil", "create", "-volname", "Mokka", "-srcfolder", stage,
            "-fs", "HFS+", "-format", "UDZO", "-ov", dmg)

    print("OK: %s" % dmg)
    print("Packages: %d. Without a license file: %s" % (len(info), ", ".join(missing) or "none"))
    if unknown:
        print("Not found in Homebrew: %s" % ", ".join(unknown))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
