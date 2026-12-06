"""Contact sheets of pictures the last data build picked automatically, for a person to check.

Reads data/new_pictures.json (written by build_data.py) and writes review/new-NN.png.
Bad picks go in scripts/banned_images.txt (one Commons file name per line); the next build skips them.
"""
import io, json, sys, time, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
UA = "MesozoicCarousel/1.0 (https://github.com/sayantandatta/mesozoic-carousel)"
COLS, ROWS, CW, CH, LABEL = 4, 5, 300, 225, 38
rev = ROOT / "review"
rev.mkdir(exist_ok=True)
for old in rev.glob("new-*.png"):
    old.unlink()
pics = json.loads((ROOT / "data/new_pictures.json").read_text()) if (ROOT / "data/new_pictures.json").exists() else []
print(f"{len(pics)} new pictures to review", file=sys.stderr)
try:
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 15); small = ImageFont.truetype("DejaVuSans.ttf", 11)
except OSError:
    font = small = ImageFont.load_default()


def fetch(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40) as r:
                return r.read()
        except Exception:
            time.sleep(2 + attempt * 3)
    return None


for s in range(0, len(pics), COLS * ROWS):
    chunk = pics[s:s + COLS * ROWS]
    sheet = Image.new("RGB", (COLS * CW, ((len(chunk) - 1) // COLS + 1) * (CH + LABEL)), (245, 245, 242))
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(chunk):
        x, y = (i % COLS) * CW, (i // COLS) * (CH + LABEL)
        data = fetch(p["img"])
        try:
            im = Image.open(io.BytesIO(data)).convert("RGBA")
            im.thumbnail((CW - 10, CH - 10))
            bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im)
            sheet.paste(bg.convert("RGB"), (x + (CW - im.width) // 2, y + (CH - im.height) // 2))
        except Exception:
            d.text((x + 10, y + CH // 2), "could not load", fill=(180, 0, 0), font=font)
        d.text((x + 6, y + CH + 2), f"{s + i + 1}. {p['name']}", fill=(0, 0, 0), font=font)
        d.text((x + 6, y + CH + 21), p["file"][:46], fill=(90, 90, 90), font=small)
        time.sleep(0.2)
    sheet.save(rev / f"new-{s // (COLS * ROWS):02d}.png", optimize=True)
print("review sheets written to review/new-*.png", file=sys.stderr)
