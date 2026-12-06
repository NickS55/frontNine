"""Draws the headline as paint masks for build_dugout.py: white letters on black, one per font and plate.

  python3 make_sign.py

Each mask covers the SIGN rectangle on the wall (see build_dugout.py), at 400 px per metre, so the
wall material can lay it over the blocks. The font is Permanent Marker from Google Fonts (Apache 2.0), in fonts/.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
LINES = ["Track the work.", "See the progress."]
FONTS = {"marker": ("PermanentMarker-Regular.ttf", 1.12)}
SIZES = {"wide": (4.7, 1.25), "tall": (2.55, 1.25)}     # metres: SIGN width per plate, z1 - z0
PX = 400

for font_key, (file, leading) in FONTS.items():
    for plate, (w_m, h_m) in SIZES.items():
        W, H = round(w_m * PX), round(h_m * PX)
        size = 40
        while True:      # the largest size at which both lines fit
            f = ImageFont.truetype(str(HERE / "fonts" / file), size + 4)
            widest = max(f.getlength(t) for t in LINES)
            if widest > W * 0.94 or (size + 4) * leading * len(LINES) > H * 0.9:
                break
            size += 4
        f = ImageFont.truetype(str(HERE / "fonts" / file), size)
        im = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(im)
        step = size * leading
        top = (H - step * len(LINES)) / 2
        for i, t in enumerate(LINES):
            d.text((W / 2, top + step * (i + 0.5)), t, font=f, fill=255, anchor="mm")
        (HERE / "sign").mkdir(exist_ok=True)
        im.save(HERE / "sign" / f"{font_key}-{plate}.png")
        print(font_key, plate, im.size, "font px", size)
