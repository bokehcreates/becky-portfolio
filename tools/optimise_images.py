"""
Makes small WebP copies of the site's photos, so pages load fast.

    python3 tools/optimise_images.py

For every photo in Assets/Films/, Assets/DJ/ and Assets/Becky.jpeg it writes WebP copies
480, 960 and 1440px wide (only sizes smaller than the original) into Assets/resized/.
The originals are never changed — the photo viewer still opens them full size.

- Only new or changed photos are processed, so re-running is quick.
- Copies whose original was deleted are removed.
- Run it whenever photos are added or replaced, THEN run tools/build_pages.py
  (the pages only point at copies that exist; without them they fall back to the originals).

Requires `cwebp`:  brew install webp
"""
import os, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = "Assets/resized"
SOURCES = ["Assets/Films", "Assets/DJ", "Assets/Becky.jpeg"]
WIDTHS = (480, 960, 1440)
QUALITY = 80          # WebP quality: visually identical to the originals at display size
EXTS = (".jpg", ".jpeg", ".png", ".webp")


def slug(rel_path):
    """'Assets/Films/Big Night Out/The Big Night Out_4.jpeg' -> 'films-big-night-out-the-big-night-out-4'
    (URL-safe: no spaces, commas or apostrophes, which break srcset)."""
    stem = os.path.splitext(rel_path)[0]
    stem = stem[len("Assets/"):] if stem.startswith("Assets/") else stem
    return re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")


def variant_path(rel_path, width):
    return f"{OUT_DIR}/{slug(rel_path)}-{width}.webp"


def image_width(abs_path):
    out = subprocess.run(["sips", "-g", "pixelWidth", abs_path], capture_output=True, text=True).stdout
    return int(out.split()[-1])


def planned_widths(original_width):
    return [w for w in WIDTHS if w < original_width]


def source_images():
    for src in SOURCES:
        full = os.path.join(ROOT, src)
        if os.path.isfile(full):
            yield src
            continue
        for dirpath, _, files in os.walk(full):
            for name in sorted(files):
                if name.lower().endswith(EXTS):
                    yield os.path.relpath(os.path.join(dirpath, name), ROOT)


def main():
    cwebp = shutil.which("cwebp") or ("/opt/homebrew/bin/cwebp" if os.path.exists("/opt/homebrew/bin/cwebp") else None)
    if not cwebp:
        sys.exit("cwebp not found. Install it with:  brew install webp")

    os.makedirs(os.path.join(ROOT, OUT_DIR), exist_ok=True)
    expected, made, before, after = set(), 0, 0, 0

    for rel in source_images():
        abs_src = os.path.join(ROOT, rel)
        for w in planned_widths(image_width(abs_src)):
            rel_out = variant_path(rel, w)
            abs_out = os.path.join(ROOT, rel_out)
            expected.add(os.path.normpath(abs_out))
            if os.path.exists(abs_out) and os.path.getmtime(abs_out) >= os.path.getmtime(abs_src):
                continue
            subprocess.run([cwebp, "-quiet", "-q", str(QUALITY), "-m", "6", "-metadata", "none",
                            "-resize", str(w), "0", abs_src, "-o", abs_out], check=True)
            made += 1
        before += os.path.getsize(abs_src)

    # remove copies whose original no longer exists
    removed = 0
    for name in os.listdir(os.path.join(ROOT, OUT_DIR)):
        p = os.path.normpath(os.path.join(ROOT, OUT_DIR, name))
        if name.endswith(".webp") and p not in expected:
            os.remove(p)
            removed += 1

    after = sum(os.path.getsize(p) for p in expected)
    print(f"Made {made} new copies, removed {removed} old ones. "
          f"{len(expected)} copies in {OUT_DIR}/ ({after/1e6:.1f} MB; originals {before/1e6:.1f} MB).")


if __name__ == "__main__":
    main()
