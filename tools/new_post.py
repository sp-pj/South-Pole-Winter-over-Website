#!/usr/bin/env python3
"""
Create a new post and shrink its photos for satellite upload, in one step.

    python3 tools/new_post.py "First sunset" ~/Desktop/sunset-photos/
    python3 tools/new_post.py "Hello" ~/Downloads/me.jpg ~/Downloads/view.jpg   # individual photos
    python3 tools/new_post.py "Aurora" ~/Pictures/aurora --cover IMG_0412.jpg      # choose the cover photo
    (Titles containing ! must use single quotes in Terminal: 'Hello!')
    python3 tools/new_post.py "Quick note" --dispatch            # text-only quick update
    python3 tools/new_post.py "Aurora" ~/Pictures/aurora --max 1400 --quality 75

What it does:
  * makes content/posts/YYYY-MM-DD-title/index.md from a template
  * copies each photo in, resized so the long edge is <= --max pixels (default 1600),
    re-saved as JPEG (default quality 80), rotated upright, metadata stripped
  * makes --cover PHOTO the cover (renamed cover.jpg); otherwise a photo already named cover.*,
    otherwise the first photo alphabetically
  * prints the total upload size so you know what you're about to push

Your full-resolution originals are never modified.
Requires Pillow:  python3 -m pip install pillow  (pillow-heif too, for iPhone .HEIC photos)
"""
import argparse, datetime, re, shutil, sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow isn't installed. Run:  python3 -m pip install pillow")
try:
    from pillow_heif import register_heif_opener  # optional: iPhone HEIC support
    register_heif_opener()
except ImportError:
    pass

EXTS = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".tif", ".tiff"}
ROOT = Path(__file__).resolve().parent.parent


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "post"


def shrink(src, dst, max_px, quality):
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)  # rotate per camera orientation
        im.thumbnail((max_px, max_px), Image.LANCZOS)
        if im.mode not in ("RGB", "L"):
            im = im.convert("RGB")
        im.save(dst, "JPEG", quality=quality, optimize=True, progressive=True)  # no EXIF = no metadata
    return dst.stat().st_size


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("title")
    ap.add_argument("photos", nargs="*", help="a folder of photos and/or individual photo files (optional)")
    ap.add_argument("--cover", help="file name of the photo to use as the cover, e.g. IMG_0412.jpg")
    ap.add_argument("--dispatch", action="store_true", help="short text-only quick update")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--max", type=int, default=1600, help="long edge in pixels (default 1600)")
    ap.add_argument("--quality", type=int, default=80, help="JPEG quality 1-95 (default 80)")
    a = ap.parse_args()

    post = ROOT / "content" / "posts" / f"{a.date}-{slugify(a.title)}"
    if post.exists():
        sys.exit(f"{post} already exists. Pick another title or delete that folder.")

    names, total, files, cover_file = [], 0, [], None
    if a.photos:
        files = []
        for item in a.photos:
            path = Path(item).expanduser()
            if path.is_dir():
                files += sorted(p for p in path.iterdir() if p.suffix.lower() in EXTS)
            elif path.is_file() and path.suffix.lower() in EXTS:
                files.append(path)
            else:
                print(f"Skipping {item}: not found, or not a photo (jpg/png/heic/webp/tif).")
        if not files:
            print("No photos found.")
        cover_file = None
        if a.cover:
            want = a.cover.lower()
            matches = [p for p in files if p.name.lower() == want or p.stem.lower() == Path(want).stem]
            if not matches:
                sys.exit(f"--cover {a.cover}: no photo with that name among: " + ", ".join(p.name for p in files))
            cover_file = matches[0]
        elif any(p.stem.lower() == "cover" for p in files):
            cover_file = next(p for p in files if p.stem.lower() == "cover")
        elif files:
            cover_file = files[0]
        if cover_file:  # list the cover first
            files = [cover_file] + [p for p in files if p != cover_file]
    post.mkdir(parents=True)
    if files:
        for p in files:
            stem = "cover" if p == cover_file else slugify(p.stem)
            dst = post / f"{stem}.jpg"
            size = shrink(p, dst, a.max, a.quality)
            total += size
            names.append(dst.name)
            print(f"  {p.name:<32} -> {dst.name:<28} {size/1024:6.0f} KB")

    caps = "\n".join(f'  {n}: ""' for n in names if not n.startswith("cover"))
    fm = [
        "---",
        f'title: "{a.title}"',
        f"date: {a.date}",
    ]
    if a.dispatch:
        fm += ["dispatch: true", "---", "", "Write your quick update here.", ""]
    else:
        fm += ["dayNumber:", 'coverCaption: ""',
               '# Which part of the cover to keep when it is cropped: top, bottom, left, right,',
               '# "top left", or exact percentages "50% 30%" (left-right, top-bottom).',
               'coverFocus: "center"', "tags: []", "captions:", caps or "  # photo.jpg: \"caption\"", "---", "",
               "Write your update here.", "", "{{< gallery >}}", ""]
    (post / "index.md").write_text("\n".join(fm))

    print(f"\nCreated {post.relative_to(ROOT)}/index.md")
    if names:
        print(f"{len(names)} photos, {total/1024/1024:.2f} MB total to upload.")
    print("Preview with:  hugo server   then open http://localhost:1313")


if __name__ == "__main__":
    main()
