#!/usr/bin/env python3
"""Bundle check: counts, image sizes and exact duplicates.

Usage:
    python3 scripts/verify_bundle.py --bundle ./my-bundle --config config.yaml

The script only helps. It does not replace opening every file at full
size and checking it with your eyes (see templates/checklist.md).

Config parsing is deliberately simple: it reads `items_per_category`
and each category's `folder`, `width` and `height` from a YAML file
with the shape of config.example.yaml. No PyYAML needed.
"""
import argparse
import hashlib
import os
import re
import sys
from collections import defaultdict

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp"}

# Script messages: Bengali by default, English with BUNDLE_LANG=en.
LANG = os.environ.get("BUNDLE_LANG", "bn").lower()
EN = LANG.startswith("en")


def T(bn, en):
    return en if EN else bn


def parse_config(path):
    items = None
    categories = []
    current = None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            m = re.match(r"items_per_category:\s*(\d+)", line)
            if m:
                items = int(m.group(1))
            if re.match(r"\s+-\s+name:", line):
                current = {}
                categories.append(current)
            if current is not None:
                for key in ("folder", "width", "height"):
                    m = re.match(rf"\s+{key}:\s*(\S+)", line)
                    if m:
                        current[key] = m.group(1).strip().strip('"').strip("'")
    for cat in categories:
        for key in ("width", "height"):
            if key in cat:
                cat[key] = int(cat[key])
    return items, categories


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--config")
    ap.add_argument("--items", type=int, help="override items_per_category")
    args = ap.parse_args()

    items, categories = (None, [])
    if args.config:
        items, categories = parse_config(args.config)
    if args.items:
        items = args.items

    try:
        from PIL import Image
    except ImportError:
        Image = None

    bundle = args.bundle
    if not categories:
        categories = [
            {"folder": d, "width": None, "height": None}
            for d in sorted(os.listdir(bundle))
            if os.path.isdir(os.path.join(bundle, d))
        ]

    problems = []
    hashes = defaultdict(list)
    print(f"{T('বান্ডেল', 'Bundle')}: {bundle}")
    for cat in categories:
        folder = os.path.join(bundle, cat["folder"])
        if not os.path.isdir(folder):
            print(f"[X] {cat['folder']}: {T('ফোল্ডার নেই', 'folder missing')}")
            problems.append(cat["folder"])
            continue
        files = sorted(
            f for f in os.listdir(folder)
            if os.path.isfile(os.path.join(folder, f))
        )
        images = [f for f in files if os.path.splitext(f)[1].lower() in IMAGE_EXTS]
        line = f"{cat['folder']}: {len(files)} {T('ফাইল', 'files')}, {len(images)} {T('ছবি', 'images')}"
        if items:
            line += f" ({T('আশা', 'expected')}: {items})"
            if len(images) != items:
                line += T("  <- সংখ্যা মেলেনি, দেখুন", "  <- count mismatch, check")
        print(line)
        for name in images:
            path = os.path.join(folder, name)
            hashes[file_hash(path)].append(os.path.join(cat["folder"], name))
            if Image is not None and cat.get("width") and cat.get("height"):
                try:
                    with Image.open(path) as im:
                        if im.size != (cat["width"], cat["height"]):
                            print(f"  [!] {name}: {T('মাপ', 'size')} {im.size}, {T('আশা', 'expected')} "
                                  f"{cat['width']}x{cat['height']}")
                except Exception as exc:  # noqa: BLE001 - report and continue
                    print(f"  [!] {name}: {T('খোলা যায়নি', 'could not open')}: {exc}")
                    problems.append(path)

    dupes = {h: ps for h, ps in hashes.items() if len(ps) > 1}
    if dupes:
        print("\n" + T("হুবহু ডুপ্লিকেট:", "Exact duplicates:"))
        for paths in dupes.values():
            print("  " + " = ".join(paths))
            problems.extend(paths)
    else:
        print("\n" + T("হুবহু ডুপ্লিকেট: নেই", "Exact duplicates: none"))

    if Image is None:
        print(T("সতর্কতা: Pillow নেই, মাপ যাচাই হয়নি।", "Warning: no Pillow, sizes not checked."))

    if problems:
        print(T(f"\nসমস্যা: {len(problems)}টি। চোখে দেখে ঠিক করুন।", f"\nProblems: {len(problems)}. Fix by visual checking."))
        return 1
    print(T("\nসংখ্যা, মাপ ও ডুপ্লিকেট যাচাই শেষ। চোখে দেখার যাচাই বাকি।", "\nCount, size and duplicate check done. Visual checking remains."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
