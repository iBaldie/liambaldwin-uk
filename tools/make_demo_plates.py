#!/usr/bin/env python3
"""Pre-render the demo page for /loupe/: one multiply-ready layer per ink plate (C, M, Y, K plus two
example spots), the all-plates composite, the plain RGB page, and an over-limit highlight mask.
Source: the landscape from inside the Loupe app icon (lens_source.jpg).  Run: python3 tools/make_demo_plates.py
Outputs go to public/assets/img/demo-*.webp and tools/demo_points.json (values read at cursor stops)."""
import json, colorsys
import numpy as np
from PIL import Image, ImageFilter

SRC = "/workspace/loupe-icon/work/lens_source.jpg"
OUT = "/workspace/liambaldwin-uk/public/assets/img"
W, H = 960, 600
PAGE_MM = (96.0, 60.0)
INK = {
    "c": (0, 174, 239), "m": (236, 0, 140), "y": (255, 240, 0), "k": (35, 31, 32),
    "violet": (181, 123, 196), "orange": (253, 161, 51),
}

im = Image.open(SRC).convert("RGB")
w, h = im.size
top = 50
im = im.crop((0, top, w, top + int(w * H / W))).resize((W, H), Image.Resampling.LANCZOS)
im.save(f"{OUT}/demo-page-rgb.webp", "WEBP", quality=84, method=6)
rgb = np.asarray(im, np.float32) / 255

c = 1 - rgb[..., 0]; m = 1 - rgb[..., 1]; y = 1 - rgb[..., 2]
k = np.clip(np.minimum(np.minimum(c, m), y) - 0.30, 0, 1) * 0.9
C = np.clip(c - k, 0, 1); M = np.clip(m - k, 0, 1); Y = np.clip(y - k, 0, 1); K = k

# hue-driven example spots
hsv = np.zeros_like(rgb)
flat = rgb.reshape(-1, 3)
hs = np.array([colorsys.rgb_to_hsv(*p) for p in flat[:: 1]], np.float32).reshape(H, W, 3)
hue = hs[..., 0] * 360; sat = hs[..., 1]; val = hs[..., 2]
def band(a, b, soft):
    return np.clip(np.minimum((hue - a) / soft, (b - hue) / soft), 0, 1)
w_or = band(8, 52, 14) * np.clip((sat - .35) / .25, 0, 1)          # sunset glow
hue_w = hue + (hue < 30) * 360
w_vi = np.clip(np.minimum((hue_w - 300) / 20, (378 - hue_w) / 14), 0, 1) * np.clip((sat - .12) / .2, 0, 1)  # pink/violet cloud
O = np.minimum(M, Y) * w_or
V = M * w_vi * .9
Y = np.clip(Y - O * .95, 0, 1); M = np.clip(M - O * .95 - V * .9, 0, 1)

planes = {"c": C, "m": M, "y": Y, "k": K, "orange": O, "violet": V}
comp = np.ones((H, W, 3), np.float32)
for name, cov in planes.items():
    ink = np.array(INK[name], np.float32) / 255
    layer = 1 - cov[..., None] * (1 - ink)
    comp *= layer
    Image.fromarray((np.clip(layer, 0, 1) * 255).astype(np.uint8)).save(
        f"{OUT}/demo-plate-{name}.webp", "WEBP", quality=80, method=6)
Image.fromarray((np.clip(comp, 0, 1) * 255).astype(np.uint8)).save(
    f"{OUT}/demo-page-sim.webp", "WEBP", quality=84, method=6)

tac = sum(planes.values()) * 100
print("TAC max %.0f  p95 %.0f  p80 %.0f  p50 %.0f" % (tac.max(), *np.percentile(tac, [95, 80, 50])))
LIMIT = int(round(np.percentile(tac, 78) / 5) * 5)
over = tac > LIMIT
mask = np.zeros((H, W, 4), np.uint8)
mask[..., 0], mask[..., 1], mask[..., 2] = 52, 199, 89
a = Image.fromarray((over * 150).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
mask[..., 3] = np.asarray(a)
Image.fromarray(mask, "RGBA").save(f"{OUT}/demo-overlimit.webp", "WEBP", quality=80, method=6)

STOPS = [(.17, .16), (.50, .30), (.30, .52), (.78, .50), (.55, .90), (.12, .80)]
pts = []
for fx, fy in STOPS:
    x, yy = int(fx * W), int(fy * H)
    sl = (slice(max(0, yy - 4), yy + 5), slice(max(0, x - 4), x + 5))
    vals = {n: float(planes[n][sl].mean() * 100) for n in planes}
    pts.append({"fx": fx, "fy": fy,
                "x": round(fx * PAGE_MM[0], 1), "y": round(fy * PAGE_MM[1], 1),
                "v": {n: round(v, 1) for n, v in vals.items()},
                "tac": round(sum(vals.values()), 1)})
json.dump({"means": {n: round(float(planes[n].mean()*100),1) for n in planes}, "limit": LIMIT, "pageMax": round(float(tac.max())), "pageMm": PAGE_MM, "points": pts,
           "overFrac": round(float(over.mean()), 3)},
          open("/workspace/liambaldwin-uk/tools/demo_points.json", "w"), indent=1)
print(json.dumps(pts, indent=0)[:900]); print("limit", LIMIT, "overFrac", round(float(over.mean()), 3))
