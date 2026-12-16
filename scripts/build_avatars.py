"""Build the site's avatar images from the source portraits.

Sources (not served): assets-src/avatars/zoe.jpeg, assets-src/avatars/student.jpeg (1024x1024).
Outputs (served):     static/img/<name>.webp       full portrait, 1024px, WebP q90
                      static/img/<name>-face.webp  640x640 crop around the face at native
                                                   resolution (no resizing), for small circles.

Run: python scripts/build_avatars.py
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets-src" / "avatars"
OUT = ROOT / "static" / "img"

FACE_SIDE = 640
FACE_CENTER_X = 512
FACE_TOP = 120


def build(name: str) -> None:
    img = Image.open(SRC / f"{name}.jpeg").convert("RGB")
    if img.size != (1024, 1024):
        img = img.resize((1024, 1024), Image.LANCZOS)
    img.save(OUT / f"{name}.webp", "WEBP", quality=90, method=6)
    left = FACE_CENTER_X - FACE_SIDE // 2
    face = img.crop((left, FACE_TOP, left + FACE_SIDE, FACE_TOP + FACE_SIDE))
    face.save(OUT / f"{name}-face.webp", "WEBP", quality=90, method=6)
    print(f"{name}: {name}.webp 1024px, {name}-face.webp {face.size[0]}px")


if __name__ == "__main__":
    for n in ("zoe", "student"):
        build(n)
