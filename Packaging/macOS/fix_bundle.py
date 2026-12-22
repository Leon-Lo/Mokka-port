#!/usr/bin/env python3
"""Make Mokka.app self-contained after macdeployqt.

macdeployqt copies Qt, but not all the VTK libraries (and their own
dependencies) from Homebrew. This script:

1. Finds each Mach-O file in the bundle.
2. Copies each dependency that is outside the bundle and outside the
   system (/usr/lib, /System) into Contents/Frameworks.
3. Changes the references to @executable_path/../Frameworks/...
4. Signs the bundle again (ad-hoc signature).

Usage: fix_bundle.py path/to/Mokka.app
"""

import os
import shutil
import subprocess
import sys

SEARCH_DIRS = ["/opt/homebrew/lib", "/usr/local/lib"]
SEARCH_DIRS += [os.path.join("/opt/homebrew/opt", d, "lib")
                for d in sorted(os.listdir("/opt/homebrew/opt"))] if os.path.isdir("/opt/homebrew/opt") else []


def run(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def is_macho(path):
    if os.path.islink(path) or not os.path.isfile(path):
        return False
    with open(path, "rb") as f:
        magic = f.read(4)
    return magic in (b"\xcf\xfa\xed\xfe", b"\xca\xfe\xba\xbe", b"\xfe\xed\xfa\xcf")


def install_id(path):
    """Return the install name (id) of a dylib, or None for an executable."""
    lines = run("otool", "-D", path).splitlines()[1:]
    return lines[0].strip() if lines else None


def dependencies(path):
    """Return the libraries used by 'path' (without its own install name)."""
    own = install_id(path)
    lines = run("otool", "-L", path).splitlines()[1:]
    deps = [line.strip().split(" (")[0] for line in lines]
    return [d for d in deps if d != own]


def is_system(dep):
    return dep.startswith("/usr/lib/") or dep.startswith("/System/")


def framework_split(path):
    """Return (framework_dir, rest) for a path inside X.framework, else None."""
    idx = path.find(".framework/")
    if idx < 0:
        return None
    root = path[:idx + len(".framework")]
    return root, path[idx + len(".framework/"):]


def resolve(dep, original_file):
    """Return the real file of a dependency, outside the bundle."""
    if dep.startswith("@loader_path/"):
        cand = os.path.join(os.path.dirname(original_file), dep[len("@loader_path/"):])
        return os.path.realpath(cand) if os.path.exists(cand) else None
    if dep.startswith("@rpath/"):
        name = dep[len("@rpath/"):]
        for d in [os.path.dirname(original_file)] + SEARCH_DIRS:
            cand = os.path.join(d, name)
            if os.path.exists(cand):
                return os.path.realpath(cand)
        return None
    if dep.startswith("/"):
        return os.path.realpath(dep) if os.path.exists(dep) else None
    return None


def main(app):
    app = os.path.abspath(app)
    fw_dir = os.path.join(app, "Contents", "Frameworks")
    os.makedirs(fw_dir, exist_ok=True)
    origin = {}  # Bundled file -> original file (to resolve @loader_path).

    def bundled_target(real):
        """Copy 'real' into the bundle if necessary. Return the new install name."""
        fw = framework_split(real)
        if fw:
            root, rest = fw
            dst_root = os.path.join(fw_dir, os.path.basename(root))
            if not os.path.exists(dst_root):
                shutil.copytree(root, dst_root, symlinks=True,
                                ignore=shutil.ignore_patterns("Headers", "*.prl", "cmake"))
                origin[os.path.join(dst_root, rest)] = real
            return "@executable_path/../Frameworks/%s/%s" % (os.path.basename(root), rest)
        name = os.path.basename(real)
        dst = os.path.join(fw_dir, name)
        if not os.path.exists(dst):
            shutil.copy2(real, dst)
            os.chmod(dst, 0o755)
            run("install_name_tool", "-id", "@executable_path/../Frameworks/" + name, dst)
            origin[dst] = real
        return "@executable_path/../Frameworks/" + name

    changed = True
    passes = 0
    while changed:
        changed = False
        passes += 1
        files = []
        for root, _, names in os.walk(app):
            files += [os.path.join(root, n) for n in names if is_macho(os.path.join(root, n))]
        for f in files:
            for dep in dependencies(f):
                if is_system(dep) or dep.startswith("@executable_path/"):
                    continue
                if dep.startswith("@rpath/") or dep.startswith("@loader_path/"):
                    # Already in the bundle?
                    name = dep.split("/", 1)[1]
                    if name.startswith("../"):  # e.g. @loader_path/../lib/libX.dylib
                        name = os.path.basename(name)
                    if os.path.exists(os.path.join(fw_dir, name)):
                        new = "@executable_path/../Frameworks/" + name
                        run("install_name_tool", "-change", dep, new, f)
                        changed = True
                        continue
                real = resolve(dep, origin.get(f, f))
                if real is None:
                    print("WARNING: cannot resolve %s (needed by %s)" % (dep, os.path.relpath(f, app)))
                    continue
                if real.startswith(app):
                    continue
                new = bundled_target(real)
                run("install_name_tool", "-change", dep, new, f)
                changed = True
        if passes > 50:
            sys.exit("ERROR: too many passes, the dependency graph does not converge.")

    # Check: no reference outside the bundle and the system.
    bad = []
    for root, _, names in os.walk(app):
        for n in names:
            f = os.path.join(root, n)
            if is_macho(f):
                bad += ["%s -> %s" % (os.path.relpath(f, app), d) for d in dependencies(f)
                        if d.startswith("/") and not is_system(d)]
    if bad:
        print("ERROR: references outside the bundle:\n  " + "\n  ".join(bad[:20]))
        sys.exit(1)

    run("codesign", "--force", "--deep", "--sign", "-", app)
    run("codesign", "--verify", "--deep", "--strict", app)
    print("OK: %s is self-contained (%d passes)." % (app, passes))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
