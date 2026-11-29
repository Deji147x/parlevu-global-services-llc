"""Get an on-topic hero image for a blog post (1200x630 JPEG at images/blog/{slug}.jpg).

Uses the shared cover-image service in hermes-command-center/scripts/hero_image.py,
which every brand uses:
  1. Pollinations AI image from the post's image_prompt (needs POLLINATIONS_API_KEY;
     anonymous requests have been refused since late 2026);
  2. a Pexels photo found with this repo's topic search terms
     (tools/regen_hero_images.py QUERIES), never reusing another post's photo.

There is no generic stock-photo fallback any more. If neither source finds an
on-topic image this raises, so publish_next.py stops before writing anything and
the post goes out on a later run instead of with an unrelated picture.

Usage:  python tools/gen_image.py <slug> "<prompt>"
"""
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
IMG_DIR = REPO / "images" / "blog"
USED = REPO / "drafts" / "hero_review" / "pexels_used.tsv"
SHARED = Path(os.environ.get("HERO_IMAGE_DIR",
                             Path.home() / "hermes-command-center" / "scripts"))


class NoImage(RuntimeError):
    pass


def _queries(slug):
    sys.path.insert(0, str(REPO / "tools"))
    from regen_hero_images import pexels_queries
    return pexels_queries(slug)


def generate(slug: str, prompt: str) -> str:
    """Return the image's site-relative path, or raise NoImage."""
    out = IMG_DIR / f"{slug}.jpg"
    if out.exists() and out.stat().st_size > 10_000:
        return f"images/blog/{slug}.jpg"
    if not (SHARED / "hero_image.py").exists():
        raise NoImage(f"shared image service not found at {SHARED}")
    sys.path.insert(0, str(SHARED))
    from hero_image import get_image
    if get_image(slug, prompt, _queries(slug), out, used_file=USED):
        return f"images/blog/{slug}.jpg"
    raise NoImage(f"NO IMAGE: no on-topic hero for {slug}; not publishing it with an unrelated photo")


if __name__ == "__main__":
    print(generate(sys.argv[1], sys.argv[2]))
