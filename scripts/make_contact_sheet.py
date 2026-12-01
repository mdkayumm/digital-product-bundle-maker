#!/usr/bin/env python3
"""Contact sheets for visual checking: one sheet per category folder.

Usage:
    python3 scripts/make_contact_sheet.py --bundle ./my-bundle --out ./sheets

Labels use plain numbers (no shaped text), so the sheets stay readable.
Open each sheet at full size and check every design, including edges.
Needs Pillow: pip install Pillow
"""
import argparse
import os

from PIL import Image, ImageDraw

COLS = 5
THUMB_W = 360


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bundle", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    for folder in sorted(os.listdir(args.bundle)):
        fdir = os.path.join(args.bundle, folder)
        if not os.path.isdir(fdir):
            continue
        files = sorted(
            f for f in os.listdir(fdir)
            if os.path.splitext(f)[1].lower() in {".jpg", ".jpeg", ".png", ".webp"}
        )
        if not files:
            continue
        thumbs = []
        for name in files:
            try:
                im = Image.open(os.path.join(fdir, name)).convert("RGB")
            except Exception as exc:  # noqa: BLE001
                print(f"skip {name}: {exc}")
                continue
            h = int(im.height * THUMB_W / im.width)
            thumbs.append((name, im.resize((THUMB_W, h))))
        if not thumbs:
            continue
        cell_h = max(t.height for _, t in thumbs) + 30
        rows = (len(thumbs) + COLS - 1) // COLS
        sheet = Image.new("RGB", (COLS * THUMB_W, rows * cell_h), "white")
        draw = ImageDraw.Draw(sheet)
        for i, (name, thumb) in enumerate(thumbs):
            x, y = (i % COLS) * THUMB_W, (i // COLS) * cell_h
            sheet.paste(thumb, (x, y + 30))
            draw.text((x + 6, y + 8), f"{i + 1}. {name[:40]}", fill="black")
        out = os.path.join(args.out, f"{folder}.jpg")
        sheet.save(out, quality=85)
        print(f"{folder}: {len(thumbs)} -> {out}")


if __name__ == "__main__":
    main()
