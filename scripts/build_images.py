"""Make web-ready copies of the original photos.

Usage:  python scripts/build_images.py <folder-with-originals> public/assets

Expects <originals>/racing/*.jpg, <originals>/nature/*.jpg, about/, site/logo.jpg
and home/home-background.mp4 (the layout of the Adobe Portfolio export zips).

For every photo it writes:
  photos/<gallery>/<name>.jpg         long edge 2400 px, quality 82 (lightbox)
  photos/<gallery>/thumbs/<name>.jpg  long edge 900 px, quality 78 (grid)
All EXIF metadata (including GPS location) is removed; orientation is applied first.
It also writes photos/manifest.json with each file's width and height.
"""
import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageOps

FULL, THUMB = 2400, 900


def save(img, path, edge, quality):
    im = img.copy()
    im.thumbnail((edge, edge), Image.LANCZOS)
    path.parent.mkdir(parents=True, exist_ok=True)
    # No exif= argument, so no metadata is written.
    im.save(path, "JPEG", quality=quality, progressive=True)
    return im.size


def main(src, out):
    src, out = Path(src), Path(out)
    manifest = {}
    for gallery in ("racing", "nature"):
        items = []
        for f in sorted((src / gallery).glob("*.jpg")):
            img = ImageOps.exif_transpose(Image.open(f)).convert("RGB")
            w, h = save(img, out / "photos" / gallery / f.name, FULL, 82)
            tw, th = save(img, out / "photos" / gallery / "thumbs" / f.name, THUMB, 78)
            items.append({"file": f.name, "w": w, "h": h, "tw": tw, "th": th})
        manifest[gallery] = items
    img = ImageOps.exif_transpose(Image.open(src / "about" / "about-photo.jpg")).convert("RGB")
    manifest["about"] = dict(zip(("w", "h"), save(img, out / "photos" / "about" / "about-photo.jpg", 1600, 82)))
    logo = ImageOps.exif_transpose(Image.open(src / "site" / "logo.jpg")).convert("RGB")
    save(logo, out / "img" / "logo.jpg", 256, 85)
    for size, name in ((32, "favicon-32.png"), (180, "apple-touch-icon.png"), (512, "icon-512.png")):
        logo.resize((size, size), Image.LANCZOS).save(out / "img" / name, "PNG")
    (out / "video").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src / "home" / "home-background.mp4", out / "video" / "home-background.mp4")
    # Adobe exported the Nature gallery's cover image with the Racing photos; move it.
    cover = next((i for i in manifest["racing"] if i["file"] == "racing-cover.jpg"), None)
    if cover:
        manifest["racing"].remove(cover)
        for sub in ("", "thumbs/"):
            (out / "photos" / "racing" / f"{sub}racing-cover.jpg").replace(out / "photos" / "nature" / f"{sub}nature-cover.jpg")
        manifest["nature"].append({**cover, "file": "nature-cover.jpg"})
    (out / "photos" / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print({k: len(v) if isinstance(v, list) else v for k, v in manifest.items()})


if __name__ == "__main__":
    main(*sys.argv[1:3])
