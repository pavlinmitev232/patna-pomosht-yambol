# Optimizes source photos into responsive WebP + JPG files with SEO-friendly names.
from pathlib import Path
from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OLD = ROOT / "old-assets"
OUT = ROOT / "site" / "img"

IMAGES = {
    "patna-pomosht-yambol-mercedes-atego": OLD / "eu-patna-pomosh-avtomobili.jpg",
    "transport-traktor-john-deere-yambol": OLD / "eu-putna-pomosh-za-selskostopanska-i-stroitelna-tekhnika.jpg",
    "repatrak-man-20-tona-zemedelska-tehnika": OLD / "up-man-repatrak.jpg",
    "niskoplatformeno-remarke-seyalka-kuhn": OLD / "up-daf-seyalka.jpg",
    "izvangabariten-transport-remarke-daf": OLD / "up-daf-remarke.jpg",
    "repatrirane-bmw-x5-yambol": OLD / "eu-patna-pomosht-yambol.jpg",
    "repatrak-ford-transit-mercedes": OLD / "eu-transport.jpg",
    "denonoshtna-patna-pomosht-nosht": OLD / "eu-patna-pomosht.jpg",
    "patna-pomosht-man-platforma": OLD / "eu-dostavka-na-gorivo-yambol.jpg",
    "transport-malak-traktor-repatrak": OLD / "eu-avtodiagnostika.jpg",
}
WIDTHS = [480, 960, 1440]

def main():
    for name, src in IMAGES.items():
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        w, h = im.size
        for old in OUT.glob(f"{name}-*.webp"):
            old.unlink()
        for tw in [x for x in WIDTHS if x < w] + ([w] if w <= WIDTHS[-1] else []):
            r = im.resize((tw, round(h * tw / w)), Image.LANCZOS) if tw < w else im
            r.save(OUT / f"{name}-{tw}.webp", "WEBP", quality=78, method=6)
        og = im.resize((1200, round(h * 1200 / w)), Image.LANCZOS) if w > 1200 else im
        og.save(OUT / f"{name}.jpg", "JPEG", quality=80, optimize=True, progressive=True)
        print(name, im.size)
    # icons
    fav = Image.open(OLD / "com-favicon.png").convert("RGBA")
    for s in (32, 180, 192, 512):
        fav.resize((s, s), Image.LANCZOS).save(ROOT / "site" / f"icon-{s}.png", optimize=True)
    fav.resize((48, 48), Image.LANCZOS).save(ROOT / "site" / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])

if __name__ == "__main__":
    main()
