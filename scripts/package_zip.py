#!/usr/bin/env python3
"""Zip the verified bundle: one zip, only with explicit permission.

Usage:
    python3 scripts/package_zip.py --bundle ./my-bundle --out bundle.zip --yes
    python3 scripts/package_zip.py --bundle ./my-bundle --out bundle.zip --yes --verify --config config.yaml

Without --yes the script refuses. Run verify_bundle.py first, or pass
--verify. The zip keeps one folder per category, as the bundle is laid out.
"""
import argparse
import os
import subprocess
import sys
import zipfile

SKIP = {".DS_Store", "__pycache__"}

# Script messages: English by default, Bengali with BUNDLE_LANG=bn.
LANG = os.environ.get("BUNDLE_LANG", "en").lower()
EN = LANG.startswith("en")


def T(bn, en):
    return en if EN else bn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--yes", action="store_true",
                    help="I permit creating this zip now")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--config")
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    if not args.yes:
        print(T("জিপ বানাতে --yes লাগবে। অনুমতি ছাড়া জিপ বানানো যাবে না।", "Creating a zip needs --yes. No zip without permission."))
        return 2
    if os.path.exists(args.out) and not args.overwrite:
        print(T(f"{args.out} আছে। --overwrite দিলে বদলানো হবে।", f"{args.out} exists. Pass --overwrite to replace it."))
        return 2
    if args.verify:
        cmd = [sys.executable, os.path.join(os.path.dirname(__file__),
                                            "verify_bundle.py"),
               "--bundle", args.bundle]
        if args.config:
            cmd += ["--config", args.config]
        if subprocess.run(cmd, check=False).returncode != 0:
            print(T("যাচাই পাস হয়নি, জিপ বানানো হলো না।", "Verification did not pass, no zip made."))
            return 1

    count = 0
    with zipfile.ZipFile(args.out, "w", zipfile.ZIP_DEFLATED) as zf:
        for root, _dirs, files in os.walk(args.bundle):
            for name in sorted(files):
                if name in SKIP:
                    continue
                path = os.path.join(root, name)
                zf.write(path, os.path.relpath(path, args.bundle))
                count += 1
    print(f"{T('জিপ', 'Zip')}: {args.out} ({count} {T('ফাইল', 'files')}, {os.path.getsize(args.out)} {T('বাইট', 'bytes')})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
