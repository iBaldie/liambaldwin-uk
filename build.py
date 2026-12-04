#!/usr/bin/env python3
"""Generates the static pages. Run: python3 build.py  (outputs are committed; Netlify just serves the repo root).
News thumbnails are downloaded or generated at build time (needs Pillow) and written to public/assets/img/news/.
"""
import os, html, json, re, io, math, urllib.parse, urllib.request, urllib.error
from datetime import date
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SITE="https://liambaldwin.uk"
DMG_URL="https://github.com/iBaldie/liambaldwin-uk/releases/download/loupe-v1.0.0/Loupe-1.0.0.dmg"
DMG_BYTES="50,392,898"; DMG_SIZE="50.4 MB"
DMG_SHA="71b7b60d030fcf25fd2236057e8a12eb180302a849c492c3e176c2a8d2510732"
ISSUES="https://github.com/iBaldie/liambaldwin-uk/issues"
GH="https://github.com/iBaldie/"
COMPANY_URL="https://printevolved.co.uk/"

# ---------------- Home page config ----------------
ROLE_TITLE = "Chief Technology Officer"
COMPANY = "Print Evolved"
# Confirmed by Liam, 4 Dec 2026. A missing url is omitted from the page (SHOW_PLACEHOLDERS must stay False).
SOCIAL = [
    {"key": "github",   "name": "GitHub",   "url": GH},
    {"key": "linkedin", "name": "LinkedIn", "url": "https://www.linkedin.com/in/liambaldwin/"},
    {"key": "x",        "name": "X",        "url": "https://x.com/ibaldie"},  # handle @ibaldie
    {"key": "spotify",  "name": "Spotify",  "url": "https://open.spotify.com/user/ibaldie"},
]
SHOW_PLACEHOLDERS = False
# Now playing. Live via /.netlify/functions/now-playing (also /api/now-playing).
# Secrets live in Netlify env vars, not in this repo. The sample markup is the JS fallback.
NOW_PLAYING = {
    "live": True,
    "endpoint": "/api/now-playing",
    "profile": "https://open.spotify.com/user/ibaldie",
}
# Press / articles. Hidden if empty. Newest first. Title and date taken from the page, not guessed.
NEWS = [
    {
        "id": "loupe",
        "title": "Loupe 1.0 for Mac is out",
        "source": "liambaldwin.uk",
        "date": "2026-12-04",
        "url": "/loupe/",
    },
    {
        "id": "gelato-print-site",
        "title": "How Print Evolved got a new print site live in hours with GelatoConnect Skills",
        "source": "Gelato",
        "date": "2026-11-20",
        "url": "https://www.gelato.com/connect/blog/print-evolved-new-print-site-in-hours-with-ai",
        # Verified page image; Gelato's CDN currently challenges automated fetches, so the build falls back.
        "image": "https://www.gelato.com/hubfs/Print-Evolved-16x9.png",
    },
    {
        "id": "gelato-ai-printing",
        "title": "AI in the printing industry: what three print shops built with GelatoConnect Skills in two weeks",
        "source": "Gelato",
        "date": "2026-11-20",
        "url": "https://www.gelato.com/connect/blog/ai-printing-industry-gelatoconnect-skills",
        # Official Gelato symbol from tools/brand/gelato_logo_black.svg (Storyblok CDN).
        # The article's OG is a wide 1120x420 email banner that crops poorly to the 80px tile.
        "logo": True,
    },
    {
        "id": "printweek-mail",
        "title": "Print Evolved transforms its mail fulfilment operations",
        "source": "Printweek",
        "date": "2026-03-30",
        "url": "https://www.printweek.com/content/news/print-evolved-transforms-its-mail-fulfilment-operations",
        "image": "https://www.printweek.com/media/a25g3uz2/liam-adam-1-print-evolved.jpg?rxy=0.2279697663947077,0.22657781079117703&width=1002&height=564&v=1dcb55726f64c10",
    },
    {
        "id": "digital-printer-mail",
        "title": "Print Evolved launches mail fulfilment centre with Quadient partnership",
        "source": "Digital Printer",
        "date": "2026-03-10",
        "url": "https://www.digitalprintermag.co.uk/news/129742/print-evolved-launches-mail-fulfilment-centre-with-quadient-partnership/",
        "image": "https://www.digitalprintermag.co.uk/wp-content/uploads/The-Print-Evolved-fulfilment-facility-from-Quadient.png",
    },
    {
        "id": "print-monthly-mail",
        "title": "Print Evolved and Quadient launch new intelligent mail fulfilment centre",
        "source": "Print Monthly",
        "date": "2026-03-05",
        "url": "https://www.printmonthly.co.uk/news/kit-consumables/print-evolved-and-quadient-launch-new-intelligent-mail-fulfilment-centre/",
        "image": "https://www.printmonthly.co.uk/wp-content/uploads/2026/03/KIT-CON_evolved-main.jpg",
    },
    {
        "id": "printweek-kingsline",
        "title": "60 seconds with Kingsline",
        "source": "Printweek",
        "date": "2015-06-29",
        "url": "https://www.printweek.com/content/features/60-seconds-with-kingsline",
        "image": "https://www.printweek.com/media/op1lpjnf/comm-kingsline-staff-lineup.jpg?width=1002&height=564&v=1d9e8375fc06570",
    },
    {
        "id": "digital-printer-awards",
        "title": "The Digital Printer Awards honour the best of digital print",
        "source": "Digital Printer",
        "date": "2013-10-04",
        "url": "https://www.digitalprintermag.co.uk/news/31030/the-digital-printer-awards-honour-the-best-of-digital-print/",
        "award": "Supreme Winner",
        # No usable article hero (no og:image; the page image is a wide logo). Fallback is used.
    },
]

# About: not part of the chosen design. If wanted later it must come from Liam's confirmed public LinkedIn only.

REG='<svg class="reg {c}" viewBox="0 0 34 34" fill="none" stroke="currentColor" stroke-width="1" aria-hidden="true"><circle cx="17" cy="17" r="8"/><path d="M17 1v32M1 17h32"/></svg>'
BAR='<div class="colorbar" aria-hidden="true"><i style="background:var(--c)"></i><i style="background:var(--m)"></i><i style="background:var(--y)"></i><i style="background:var(--k)"></i><i class="g"></i><i style="background:#ddd"></i><i style="background:#bbb"></i><i style="background:#999"></i><i style="background:#777"></i><i style="background:#555"></i></div>'
MINIBAR='<span class="bar" aria-hidden="true"><i style="background:var(--c)"></i><i style="background:var(--m)"></i><i style="background:var(--y)"></i><i style="background:var(--k)"></i></span>'
LOGO='<svg viewBox="0 0 34 34" aria-hidden="true"><circle cx="17" cy="17" r="12.5" fill="#fff" stroke="#15151a" stroke-width="2"/><circle cx="12.5" cy="14" r="2.6" fill="#00a0e3"/><circle cx="21" cy="13" r="2.6" fill="#e6007e"/><circle cx="14" cy="21.5" r="2.6" fill="#ffd500"/><circle cx="21.5" cy="21" r="2.1" fill="#1a1a1a"/><path d="M26 26l6 6" stroke="#15151a" stroke-width="3" stroke-linecap="round"/></svg>'
DL_ICON='<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12m0 0l-5-5m5 5l5-5M4 21h16"/></svg>'

def page(path, title, desc, body, current, extra_head="", og="/assets/og.png"):
    depth = path.count("/")
    canon = SITE + "/" + path.replace("index.html","")
    def nav(href,label,key): 
        c=' aria-current="page"' if current==key else ''
        return f'<li><a href="{href}"{c}>{label}</a></li>'
    return f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#f7f5f0">
<meta property="og:type" content="website"><meta property="og:site_name" content="Liam Baldwin">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/favicon-192.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="stylesheet" href="/assets/style.css">
{extra_head}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap">
<a class="brand" href="/">{LOGO}<span>Liam Baldwin</span></a>
<nav aria-label="Main"><ul>{nav("/","Home","home")}{nav("/loupe/","Loupe","loupe")}</ul></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="site-footer"><div class="wrap">
<div><div>© 2026 Liam Baldwin</div>{BAR}</div>
<ul><li><a href="/">Home</a></li><li><a href="/loupe/">Loupe</a></li><li><a href="/loupe/licences/">Licences &amp; credits</a></li><li><a href="{GH}" rel="me noopener">GitHub</a></li></ul>
</div></footer>
</body>
</html>
'''

# ---------------- Home (dark, Fantasy-inspired; standalone head and CSS, not shared with /loupe/) ----------------

def social_links():
    out = []
    for it in SOCIAL:
        if it["url"]:
            out.append(f'<a class="ul" href="{html.escape(it["url"])}" rel="me noopener"><span>{it["name"]}</span></a>')
        # else: omitted (SHOW_PLACEHOLDERS is False)
    return "\n".join(out)

def now_playing():
    live = "true" if NOW_PLAYING["live"] else "false"
    profile = NOW_PLAYING["profile"]
    return f"""<aside class="now" id="now-playing" aria-label="Spotify" data-live="{live}" data-state="listen" data-endpoint="{NOW_PLAYING['endpoint']}">
<div class="now-top"><span class="kicker">Spotify</span><span class="eq" aria-hidden="true"><i></i><i></i><i></i><i></i></span></div>
<a class="now-body" href="{profile}" rel="noopener" data-link hidden>
<span class="cover" aria-hidden="true"><span class="cover-art" data-cover></span></span>
<span class="now-meta"><span class="now-title" data-title></span><span class="now-artist" data-artist></span><span class="now-album" data-album></span></span>
</a>
<div class="playlists" data-playlists hidden></div>
<a class="listen" data-listen href="{profile}" rel="noopener">Listen on Spotify</a>
</aside>"""


# ---------------- News thumbnails (downloaded at build time, self-hosted WebP) ----------------
NEWS_THUMB_DIR = "public/assets/img/news"
NEWS_THUMB_PX = 160
NEWS_FETCH_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
)
LOUPE_ICON = "public/assets/img/loupe-icon-2x.webp"
INTER_FONT = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"
COVER_BG = (20, 17, 14)  # #14110e, same as .cover
SOURCE_MARK = {
    "gelato": "G",
    "printweek": "PW",
    "liambaldwin.uk": "LB",
    "digital printer": "DP",
    "print monthly": "PM",
}
SKIP_IMAGE_HOSTS = ("gravatar.com", "ggpht.com", "googleusercontent.com", "facebook.com", "fbcdn.net")

def _slugify(s, n=48):
    s = re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-")
    return s[:n].strip("-") or "item"

def news_slug(n):
    if n.get("id"):
        return _slugify(f"{n.get('date') or 'undated'}-{n['id']}", 72)
    return _slugify(f"{n.get('date') or 'undated'}-{n.get('source') or 'news'}-{n.get('title') or 'item'}", 72)

def source_mark(source):
    key = (source or "").strip().lower()
    if key in SOURCE_MARK:
        return SOURCE_MARK[key]
    raw = re.sub(r"[^A-Za-z0-9 ]+", " ", (source or "")).strip()
    parts = [p for p in raw.split() if p]
    if not parts:
        return "N"
    if len(parts) == 1:
        return parts[0][0].upper()
    return "".join(p[0] for p in parts[:2]).upper()

def _http_get(url, timeout=25, max_bytes=8_000_000, accept="text/html,image/*,*/*;q=0.8", referer=None):
    headers = {
        "User-Agent": NEWS_FETCH_UA,
        "Accept": accept,
        "Accept-Language": "en-GB,en;q=0.9",
    }
    if referer:
        headers["Referer"] = referer
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        ctype = (r.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        data = r.read(max_bytes + 1)
        final = r.geturl()
    if len(data) > max_bytes:
        raise ValueError("response too large")
    return data, ctype, final

def _abs_url(src, base):
    return urllib.parse.urljoin(base, html.unescape(src.strip()))

def _focal_from_url(url):
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    if "rxy" in q:
        try:
            parts = q["rxy"][0].split(",")
            return float(parts[0]), float(parts[1])
        except Exception:
            return None
    return None

def _looks_like_image_url(u):
    host = urllib.parse.urlparse(u).netloc.lower()
    if any(h in host for h in SKIP_IMAGE_HOSTS):
        return False
    path = urllib.parse.urlparse(u).path.lower()
    return bool(re.search(r"\.(jpe?g|png|webp|gif|avif)(?:$|\?)", path) or "media/" in path or "uploads/" in path or "hubfs" in path)

def extract_og_image(page_html, base_url):
    patterns = [
        r'<meta[^>]+property=["\']og:image(?::secure_url|:url)?["\'][^>]+content=["\']([^"\']+)',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+property=["\']og:image(?::secure_url|:url)?["\']',
        r'<meta[^>]+name=["\']twitter:image(?::src)?["\'][^>]+content=["\']([^"\']+)',
        r'<meta[^>]+content=["\']([^"\']+)["\'][^>]+name=["\']twitter:image(?::src)?["\']',
    ]
    candidates = []
    for pat in patterns:
        candidates.extend(re.findall(pat, page_html, re.I))
    article_types = {"article", "newsarticle", "blogposting", "webpage", "imageobject"}
    for block in re.findall(r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>', page_html, re.I | re.S):
        try:
            data = json.loads(block.strip())
        except Exception:
            continue
        nodes = data if isinstance(data, list) else data.get("@graph", [data]) if isinstance(data, dict) else []
        for node in nodes:
            if not isinstance(node, dict):
                continue
            typ = node.get("@type")
            typ = typ if isinstance(typ, str) else (typ[0] if isinstance(typ, list) and typ else "")
            if typ.lower() not in article_types and typ.lower() not in {"reportagenewsarticle"}:
                continue
            for key in ("image", "primaryImageOfPage"):
                val = node.get(key)
                if isinstance(val, str):
                    candidates.append(val)
                elif isinstance(val, dict) and val.get("url"):
                    candidates.append(val["url"])
                elif isinstance(val, list):
                    for it in val:
                        if isinstance(it, str):
                            candidates.append(it)
                        elif isinstance(it, dict) and it.get("url"):
                            candidates.append(it["url"])
    seen, urls = set(), []
    page_path = urllib.parse.urlparse(base_url).path.rstrip("/")
    for c in candidates:
        u = _abs_url(c, base_url)
        if u in seen:
            continue
        seen.add(u)
        if urllib.parse.urlparse(u).path.rstrip("/") == page_path:
            continue
        urls.append(u)
    chosen = next((u for u in urls if _looks_like_image_url(u)), None)
    if not chosen:
        return None, None
    return chosen, _focal_from_url(chosen)

def decode_image(data):
    im = Image.open(io.BytesIO(data))
    im.load()
    if im.mode in ("P", "RGBA", "LA"):
        bg = Image.new("RGBA", im.size, COVER_BG + (255,))
        im = Image.alpha_composite(bg, im.convert("RGBA")).convert("RGB")
    else:
        im = im.convert("RGB")
    return im

def reasonable_editorial(im):
    w, h = im.size
    if min(w, h) < 200:
        return False
    if max(w, h) / min(w, h) > 3.2:
        return False
    return True

def square_crop(im, focal=None):
    w, h = im.size
    side = min(w, h)
    if focal:
        fx, fy = focal
        left = int(round(fx * w - side / 2))
        top = int(round(fy * h - side / 2))
        left = max(0, min(left, w - side))
        top = max(0, min(top, h - side))
    else:
        left = (w - side) // 2
        top = (h - side) // 2
    return im.crop((left, top, left + side, top + side))

def save_thumb(im, path):
    im = im.resize((NEWS_THUMB_PX, NEWS_THUMB_PX), Image.Resampling.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=0.6, percent=80, threshold=2))
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    im.save(path, "WEBP", quality=82, method=6)
    return path

def make_fallback(source, path):
    scale = 2
    S = NEWS_THUMB_PX * scale
    im = Image.new("RGB", (S, S), (8, 8, 8))
    px = im.load()
    layers = [
        ((0, 163, 224), 22, 0.00, 0.00, 0.34),
        ((228, 0, 124), 22, 8, 5, 0.26),
        ((255, 209, 0), 22, 4, 11, 0.20),
        ((90, 90, 88), 22, 11, 2, 0.16),
    ]
    radius = 2.6
    for (col, spacing, ox, oy, op) in layers:
        for y in range(-spacing, S + spacing, spacing):
            for x in range(-spacing, S + spacing, spacing):
                cx, cy = x + ox, y + oy
                r2 = radius * radius
                xmin, xmax = max(0, int(cx - radius - 1)), min(S, int(cx + radius + 2))
                ymin, ymax = max(0, int(cy - radius - 1)), min(S, int(cy + radius + 2))
                for py in range(ymin, ymax):
                    for px_ in range(xmin, xmax):
                        d2 = (px_ - cx) ** 2 + (py - cy) ** 2
                        if d2 <= r2:
                            a = op * max(0.0, 1.0 - (d2 ** 0.5) / (radius + 0.15))
                            r, g, b = px[px_, py]
                            px[px_, py] = (
                                int(r + (col[0] - r) * a),
                                int(g + (col[1] - g) * a),
                                int(b + (col[2] - b) * a),
                            )
    mark = source_mark(source)
    draw = ImageDraw.Draw(im)
    font_size = 132 if len(mark) == 1 else 100
    try:
        font = ImageFont.truetype(INTER_FONT, font_size)
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), mark, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (S - tw) / 2 - bbox[0]
    y = (S - th) / 2 - bbox[1] - 4
    draw.text((x, y), mark, font=font, fill=(232, 232, 226))
    save_thumb(im, path)

def make_loupe_thumb(path):
    """Fit the cut-out Loupe mark onto the same dark 160 tile as the other thumbs."""
    icon = Image.open(LOUPE_ICON).convert("RGBA")
    bbox = icon.getbbox()
    if bbox:
        icon = icon.crop(bbox)
    size = NEWS_THUMB_PX
    pad = int(round(size * 0.10))
    inner = size - 2 * pad
    w, h = icon.size
    scale = min(inner / float(w), inner / float(h))
    nw = max(1, int(round(w * scale)))
    nh = max(1, int(round(h * scale)))
    icon = icon.resize((nw, nh), Image.Resampling.LANCZOS)
    bg = Image.new("RGBA", (size, size), COVER_BG + (255,))
    bg.paste(icon, ((size - nw) // 2, (size - nh) // 2), icon)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    bg.convert("RGB").save(path, "WEBP", quality=88, method=6)

def _is_blocked_payload(data, ctype):
    if not data:
        return True
    head = data[:80].lstrip().lower()
    if head.startswith(b"<!doctype") or head.startswith(b"<html") or head.startswith(b"<head"):
        return True
    if ctype and "html" in ctype and not (ctype.startswith("image/")):
        return True
    return False

def fetch_news_image(n):
    """Return (bytes, focal, source_url). Prefers a verified image URL, then the article's og/hero."""
    last = None
    if n.get("image"):
        try:
            referer = n["url"] if str(n.get("url") or "").startswith("http") else None
            data, ctype, final = _http_get(n["image"], accept="image/avif,image/webp,image/apng,image/*,*/*;q=0.8", referer=referer)
            if _is_blocked_payload(data, ctype):
                raise ValueError(f"image blocked ({ctype or 'unknown type'})")
            return data, _focal_from_url(final) or _focal_from_url(n["image"]), final
        except Exception as e:
            last = e
    url = n.get("url") or ""
    if url.startswith("http://") or url.startswith("https://"):
        try:
            data, ctype, final = _http_get(url, accept="text/html,application/xhtml+xml;q=0.9,*/*;q=0.8")
            if _is_blocked_payload(data, ctype) and not (ctype or "").startswith("text/html"):
                raise ValueError(f"article blocked ({ctype})")
            if (ctype or "").startswith("image/"):
                return data, _focal_from_url(final), final
            text = data.decode("utf-8", "replace")
            img_url, focal = extract_og_image(text, final)
            if not img_url:
                raise ValueError("no og/hero image")
            img, ictype, ifinal = _http_get(img_url, accept="image/avif,image/webp,image/apng,image/*,*/*;q=0.8", referer=final)
            if _is_blocked_payload(img, ictype):
                raise ValueError(f"image blocked ({ictype or 'unknown type'})")
            return img, focal or _focal_from_url(ifinal) or _focal_from_url(img_url), ifinal
        except Exception as e:
            last = e
    raise last if last else ValueError("no image")


GELATO_MARK = "tools/brand/gelato-mark.png"


def is_letter_fallback(path, source):
    """True if path is (or is extremely close to) the litho-dot letter placeholder."""
    if not (os.path.exists(path) and os.path.getsize(path) > 0):
        return False
    import tempfile
    fd, probe = tempfile.mkstemp(suffix=".webp")
    os.close(fd)
    try:
        make_fallback(source or "News", probe)
        a = Image.open(path).convert("RGB").resize((80, 80), Image.Resampling.BILINEAR)
        b = Image.open(probe).convert("RGB").resize((80, 80), Image.Resampling.BILINEAR)
        err = (
            sum(abs(pa - pb) for pa, pb in zip(a.tobytes(), b.tobytes()))
            / float(80 * 80 * 3)
        )
        return err < 12
    finally:
        try:
            os.remove(probe)
        except OSError:
            pass

def make_brand_logo_thumb(n, path):
    """Official source logo on a white tile, for when an article has no usable OG image."""
    source = (n.get("source") or "").strip().lower()
    if source != "gelato" or not os.path.exists(GELATO_MARK):
        return False
    mark = Image.open(GELATO_MARK).convert("RGBA")
    bbox = mark.getbbox() or mark.split()[-1].getbbox()
    if bbox:
        mark = mark.crop(bbox)
    size = NEWS_THUMB_PX
    inner = int(round(size * 0.60))
    mark = mark.resize((inner, inner), Image.Resampling.LANCZOS)
    tile = Image.new("RGB", (size, size), (255, 255, 255))
    x = (size - inner) // 2
    y = (size - inner) // 2
    tile.paste(mark, (x, y), mark)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    tile.save(path, "WEBP", quality=90, method=6)
    return True

def prepare_news_thumbs():
    os.makedirs(NEWS_THUMB_DIR, exist_ok=True)
    # drop leftover thumbs from earlier slug schemes
    wanted = set()
    report = []
    for n in NEWS:
        if not n.get("url") or not n.get("title"):
            continue
        slug = news_slug(n)
        dest = os.path.join(NEWS_THUMB_DIR, slug + ".webp")
        wanted.add(os.path.basename(dest))
        kind, detail = "fallback", ""
        try:
            if n.get("logo"):
                if not make_brand_logo_thumb(n, dest):
                    raise ValueError("official source logo missing")
                kind, detail = "logo", "official %s logo" % (n.get("source") or "source")
            elif n["url"].startswith("/loupe"):
                make_loupe_thumb(dest)
                kind, detail = "icon", "current Loupe icon"
            else:
                data, focal, src = fetch_news_image(n)
                im = decode_image(data)
                if not reasonable_editorial(im):
                    raise ValueError(f"not a usable editorial image ({im.size[0]}x{im.size[1]})")
                save_thumb(square_crop(im, focal), dest)
                kind, detail = "og", src
        except Exception as e:
            # Prefer a kept OG/editorial thumb over a logo; only use the official
            # source mark when there is no good file, or the file is the letter placeholder.
            src_name = n.get("source") or "News"
            existing = os.path.exists(dest) and os.path.getsize(dest) > 0
            if existing and not is_letter_fallback(dest, src_name):
                kind, detail = n.get("thumb_kind") or "kept", "kept existing thumb (%s)" % e
                if n["url"].startswith("/loupe"):
                    kind = "icon"
                elif n.get("image"):
                    kind = "og"
            elif make_brand_logo_thumb(n, dest):
                kind, detail = "logo", "official %s logo (OG unavailable: %s)" % (n.get("source") or "source", e)
            elif existing:
                kind, detail = n.get("thumb_kind") or "kept", "kept existing thumb (%s)" % e
            else:
                make_fallback(src_name, dest)
                kind, detail = "fallback", str(e)
        n["thumb"] = "/assets/img/news/" + slug + ".webp"
        n["thumb_kind"] = kind
        report.append((kind, n["thumb"], os.path.getsize(dest), n["title"], detail))
    # clean stale files in the thumbs folder
    for name in os.listdir(NEWS_THUMB_DIR):
        if name.endswith(".webp") and name not in wanted:
            os.remove(os.path.join(NEWS_THUMB_DIR, name))
    print("news thumbs:")
    for kind, path, size, title, detail in report:
        print(f"  {kind:9} {path}  {size}B  {title}  ({detail})")
    return report

def news_thumb_markup(n, lazy=False):
    src = n.get("thumb") or ""
    if not src:
        return ""
    alt = html.escape(f"From {n.get('source') or 'the article'}")
    extra = ' loading="lazy" decoding="async"' if lazy else ' decoding="async"'
    return (
        f'<span class="cover"><span class="cover-art">'
        f'<img src="{html.escape(src)}" width="80" height="80" alt="{alt}"{extra}>'
        f"</span></span>"
    )

def news_items():
    return sorted((n for n in NEWS if n.get("url") and n.get("title")), key=lambda n: n.get("date") or "", reverse=True)

def fmt_news_date(iso):
    try:
        d = date.fromisoformat(iso)
        return f"{d.day} {d.strftime('%b')} {d.year}"
    except Exception:
        return iso or ""

def news_link_attrs(url):
    attrs = f'href="{html.escape(url)}"'
    if url.startswith("http://") or url.startswith("https://"):
        attrs += ' rel="noopener"'
    return attrs

def news_section():
    items = news_items()
    if not items:
        return ""
    n = items[0]
    title = html.escape(n["title"])
    source = html.escape(n.get("source") or "")
    when = html.escape(fmt_news_date(n.get("date") or ""))
    href = news_link_attrs(n["url"])
    more = ""
    if len(items) > 1:
        more = '<a class="listen" href="/news/">All news <span aria-hidden="true">→</span></a>'
    thumb = news_thumb_markup(n)
    return f"""<aside class="now news-card" aria-label="Recent news">
<div class="now-top"><span class="kicker">Recent news</span></div>
<a class="now-body" {href}>
{thumb}
<span class="now-meta"><span class="now-title">{title}</span><span class="now-artist">{source}</span><span class="now-album">{when}</span></span>
</a>
{more}
</aside>"""

def news_list_markup(items):
    rows = []
    for n in items:
        when = html.escape(" · ".join(x for x in (n.get("source"), fmt_news_date(n.get("date") or "")) if x))
        award = n.get("award")
        if award:
            label = html.escape(award if isinstance(award, str) and award.strip() else "Award")
            when = f'{when} <span class="award">{label}</span>'
        title = html.escape(n["title"])
        href = news_link_attrs(n["url"])
        thumb = news_thumb_markup(n, lazy=True)
        rows.append(f'<li><a {href}>{thumb}<span class="news-copy"><span class="when">{when}</span><span class="ttl">{title}</span></span></a></li>')
    return "".join(rows)

def news_page():
    items = news_items()
    inner = news_list_markup(items) if items else "<p>No articles yet.</p>"
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>News — Liam Baldwin</title>
<meta name="description" content="News and press about Liam Baldwin, Loupe, Print Evolved and Kingsline.">
<link rel="canonical" href="{SITE}/news/">
<meta name="theme-color" content="#000000">
<meta property="og:type" content="website"><meta property="og:site_name" content="Liam Baldwin">
<meta property="og:title" content="News — Liam Baldwin">
<meta property="og:description" content="News and press about Liam Baldwin, Loupe, Print Evolved and Kingsline.">
<meta property="og:url" content="{SITE}/news/"><meta property="og:image" content="{SITE}/assets/og-home.png">
<meta name="twitter:card" content="summary_large_image">
{FAVICONS}
<link rel="preload" href="/assets/fonts/space-grotesk-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/motion.css">
<link rel="stylesheet" href="/assets/home.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="shell">
<header class="top">
<a class="wordmark" href="/">Liam Baldwin</a>
<nav aria-label="Main"><a class="ul" href="/loupe/"><span>Loupe</span></a></nav>
</header>
<main id="main" class="news-page">
<h1>News</h1>
<ol>{inner}</ol>
</main>
<footer class="bottom">
<nav class="links" aria-label="Footer">
<a class="ul" href="/"><span>Home</span></a>
<a class="ul" href="/loupe/"><span>Loupe</span></a>
<a class="ul" href="/news/" aria-current="page"><span>News</span></a>
</nav>
<p class="copy">© 2026 Liam Baldwin</p>
</footer>
</div>
</body>
</html>
"""

def home_page():
    title = "Liam Baldwin"
    desc = f"Liam Baldwin, {ROLE_TITLE} at {COMPANY}. Home of Loupe, a macOS PDF viewer for print production."
    live_js = '<script src="/assets/now-playing.js" defer></script>'
    same_as = [it["url"] for it in SOCIAL if it.get("url")]
    json_ld = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": "Liam Baldwin",
        "url": SITE + "/",
        "jobTitle": ROLE_TITLE,
        "worksFor": {"@type": "Organization", "name": COMPANY, "url": COMPANY_URL},
        "sameAs": same_as,
    }
    ld = html.escape(json.dumps(json_ld, ensure_ascii=False, separators=(",", ":")), quote=False)
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{SITE}/">
<meta name="theme-color" content="#000000">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="website"><meta property="og:site_name" content="Liam Baldwin">
<meta property="og:title" content="{title}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{SITE}/"><meta property="og:image" content="{SITE}/assets/og-home.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/favicon-192.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<link rel="preload" href="/assets/fonts/space-grotesk-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/motion.css">
<link rel="stylesheet" href="/assets/home.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="shell">
<header class="top">
<a class="wordmark" href="/">Liam Baldwin</a>
<nav aria-label="Main"><a class="ul" href="/loupe/"><span>Loupe</span></a></nav>
</header>
<main id="main" class="stage">
<h1 class="name"><span class="ln">Liam</span> <span class="ln">Baldwin</span></h1>
<p class="role">{ROLE_TITLE} at <a href="{COMPANY_URL}" rel="noopener"><em>{COMPANY}</em></a>.</p>
</main>
<footer class="bottom">
{now_playing()}
{news_section()}
<div class="meta">
<nav class="links" aria-label="Elsewhere">
{social_links()}
<a class="ul" href="/loupe/"><span>Loupe</span></a>
</nav>
<p class="copy">© 2026 Liam Baldwin</p>
</div>
</footer>
</div>
{live_js if NOW_PLAYING["live"] else ""}
</body>
</html>
"""

home = ""

FAVICONS = """<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/favicon.ico" sizes="any">
<link rel="icon" type="image/png" sizes="32x32" href="/assets/favicon-32.png">
<link rel="icon" type="image/png" sizes="192x192" href="/assets/favicon-192.png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">"""

def dark_page(path, title, desc, body, current="loupe", og="/assets/og-loupe.png", extra_js=""):
    canon = SITE + "/" + path.replace("index.html", "")
    def navlink(href, label, key):
        cur = ' aria-current="page"' if current == key else ""
        return f'<a class="ul" href="{href}"{cur}><span>{label}</span></a>'
    js = f'<script src="{extra_js}" defer></script>' if extra_js else ""
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{canon}">
<meta name="theme-color" content="#000000">
<meta name="color-scheme" content="dark">
<meta property="og:type" content="website"><meta property="og:site_name" content="Liam Baldwin">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}{og}">
<meta name="twitter:card" content="summary_large_image">
{FAVICONS}
<link rel="preload" href="/assets/fonts/space-grotesk-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/motion.css">
<link rel="stylesheet" href="/assets/loupe.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="shell">
<header class="top">
<a class="wordmark" href="/">Liam Baldwin</a>
<nav class="main" aria-label="Main">{navlink("/loupe/","Loupe","loupe")}</nav>
</header>
</div>
<main id="main">
{body}
</main>
<footer class="site-end">
<p class="copy">&copy; 2026 Liam Baldwin</p>
<nav aria-label="Footer">
{navlink("/","Home","home")}
{navlink("/loupe/","Loupe","loupe")}
{navlink("/loupe/licences/","Licences","lic")}
<a class="ul" href="{GH}" rel="me noopener"><span>GitHub</span></a>
</nav>
</footer>
{js}
</body>
</html>
"""

# ---------------- Loupe ----------------
_CARD_ICO = {
    "seps": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="4.5" width="14" height="9.5" rx="1.4"/><path d="M5 16.2h14"/><path d="M5 19.5h14"/></svg>',
    "ink": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="10.4" cy="10.4" r="5.6"/><path d="M14.6 14.6L19.2 19.2"/><path d="M10.4 8.2v4.4M8.2 10.4h4.4"/></svg>',
    "boxes": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3.8" y="4.2" width="16.4" height="15.6" rx="1.4"/><rect x="6.8" y="7.2" width="10.4" height="9.6" rx="0.8"/></svg>',
    "fonts": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M6 18.5L12 5.2l6 13.3"/><path d="M8.6 13.2h6.8"/></svg>',
    "preflight": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="3.6" width="14" height="16.8" rx="2"/><path d="M8.4 9.6l2 2 4.2-4.2"/><path d="M8.4 16.2h7.2"/></svg>',
    "reports": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M7 3.6h7.2L18.4 8v12.4H7z"/><path d="M14.2 3.6V8h4.2"/><path d="M9.4 12.6h5.4M9.4 16h3.8"/></svg>',
    "swap": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M7.2 8.5H17l-2.4-2.4"/><path d="M16.8 15.5H7l2.4 2.4"/></svg>',
    "convert": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3.8" y="6.2" width="6.8" height="11.6" rx="1.2"/><rect x="13.4" y="6.2" width="6.8" height="11.6" rx="1.2"/><path d="M11.2 12h1.6"/></svg>',
    "find": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="10.2" cy="10.2" r="5.4"/><path d="M14.2 14.2L19 19"/><path d="M10.2 8.4v3.6"/></svg>',
    "pick": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M14.6 4.8l4.6 4.6-8.1 8.1-3.2.8.8-3.2z"/><path d="M13.2 6.2l4.6 4.6"/></svg>',
}
def feat(cls,title,text,icon):
    ink = cls or "c"
    return f'<div class="card ink-{ink}"><h3><span class="ico" aria-hidden="true">{_CARD_ICO[icon]}</span>{title}</h3><p>{text}</p></div>'
features = "".join([
 feat("c","Separations","An output preview rendered by MuPDF into CMYK plus one channel for every spot colour, with overprint simulation. Each plate has its own toggle, and there are All, Process and Spots presets.","seps"),
 feat("m","Ink readout &amp; TAC","See the ink percentage of every plate under the pointer, the total ink, and the page’s maximum total area coverage against a limit you set (300 % by default), with over-limit areas optionally highlighted.","ink"),
 feat("y","Page boxes","Media, Crop, Bleed, Trim and Art boxes drawn in distinct colours with sizes in millimetres. Edit them in mm or drag them on the page, then save a copy. Saves are incremental, so the original bytes are untouched.","boxes"),
 feat("k","Fonts","Per page or whole document: font name, type, whether it is embedded, subset or missing, plus encoding, object number and the pages it is used on.","fonts"),
 feat("c","Preflight","Spot colours with their alternates, overprint use, image resolution (effective ppi), output intent and PDF/X version, rich black, hairlines, bleed and box sanity, RGB images and non-embedded fonts.","preflight"),
 feat("m","Reports","Export an HTML report, a paginated A4 PDF and a JSON file next to the PDF. The app also carries a small command-line helper, <code>ppvcli</code>.","reports"),
])
edit_cards = "".join([
 feat("c","Swap colour","Replace a spot or CMYK colour with another across the whole document or just one page. It also works for colours inside DeviceN spaces.","swap"),
 feat("m","Convert to CMYK","Convert RGB, grey and other colours to CMYK. Spot colours are kept by default, and neutral greys and black can come out as black only.","convert"),
 feat("y","Find &amp; replace text","For small fixes such as a typo or a date. If the embedded font is missing a character, Loupe adds it from the same font installed on your Mac, or the closest match, and tells you which one it used.","find"),
 feat("k","Pick &amp; recolour","Click an object on the page and change its fill or stroke colour.","pick"),
])

loupe = f'''
<section class="hero">
<div class="litho" aria-hidden="true">
  <span class="rosette"><i class="c"></i><i class="m"></i><i class="y"></i></span>
  <span class="dots c"></span><span class="dots m"></span>
</div>
<p class="kicker">Loupe for Mac &middot; Version 1.0.0</p>
<div class="hero-icon">
<img src="/assets/img/loupe-icon.webp" srcset="/assets/img/loupe-icon.webp 1x, /assets/img/loupe-icon-2x.webp 2x" width="352" height="352" alt="The Loupe app icon: a 10x loupe over a printed landscape, with colour dots in the lens, registration marks and a colour bar" fetchpriority="high">
</div>
<h1>Loupe</h1>
<p class="lede">A PDF viewer for print production. Look inside the file before it goes to press.</p>
<div class="actions">
<a class="btn" href="{DMG_URL}" download>{DL_ICON}Download for Mac <small>1.0.0 &middot; {DMG_SIZE}</small></a>
</div>
</section>

<section class="section" id="features">
<div class="litho" aria-hidden="true"><span class="dots c"></span><span class="dots y"></span></div>
<div class="wrap">
<div class="section-head reveal"><h2>See what the printer will see</h2>
<p>Loupe is a native macOS app built with SwiftUI. PDFKit draws the normal view, and MuPDF does the print-accurate work.</p></div>
<div class="cards reveal">{features}</div>
</div>
</section>

<section class="section" id="demos">
<div class="wrap">
<div class="section-head reveal"><h2>Inside the app</h2>
<p>Generated from Loupe&rsquo;s real UI &mdash; the toolbar, inspector and canvas, not screenshots.</p></div>
<div class="demos">

<article class="demo reveal" data-demo="toolbar">
<h3>Toolbar</h3>
<p>Previous Page, Next Page, zoom, Fit Page, Output Preview, Page Boxes and Inspector.</p>
<div class="stage" aria-hidden="true">
  <div class="win">
    <div class="tb">
      <span class="cluster"><i class="ico chev-up"></i><i class="ico chev-dn"></i><em class="pg">1 / 8</em></span>
      <span class="cluster"><i class="ico minus"></i><em class="zm">100%</em><i class="ico plus"></i></span>
      <span class="cluster grow">
        <b>Fit Page</b>
        <b class="op">Output Preview</b>
        <b class="bx">Page Boxes</b>
        <b class="on">Inspector</b>
      </span>
    </div>
    <div class="body">
      <div class="paper scene"><span class="pl c"></span><span class="pl m"></span><span class="pl y"></span><span class="pl k"></span></div>
    </div>
  </div>
</div>
</article>

<article class="demo reveal" data-demo="ink">
<h3>Ink readout</h3>
<p>Move the pointer over the page to read ink percentages.</p>
<div class="stage" aria-hidden="true">
  <div class="win">
    <div class="tb"><span class="cluster"><em>1 / 8</em></span><span class="cluster grow"><b class="on">Inspector</b></span></div>
    <div class="body ink-body">
      <div class="paper scene"><span class="pl c"></span><span class="pl m"></span><span class="pl y"></span><span class="pl k"></span>
        <span class="glass"><span class="glass-in"></span></span>
      </div>
      <div class="pill">
        <span class="xy">x 28.4 &nbsp; y 31.2 mm</span>
        <span class="sw c"></span>C <em data-ink="C">18</em>%
        <span class="sw m"></span>M <em data-ink="M">42</em>%
        <span class="sw y"></span>Y <em data-ink="Y">55</em>%
        <span class="sw k"></span>K <em data-ink="K">4</em>%
        <strong>TAC <em data-ink="T">119</em>%</strong>
        <span class="flag">Example</span>
      </div>
    </div>
  </div>
</div>
</article>

<article class="demo reveal" data-demo="seps">
<h3>Separations</h3>
<p>Each plate has its own toggle, and there are All, Process and Spots presets.</p>
<div class="stage" aria-hidden="true">
  <div class="win">
    <div class="tb"><span class="cluster"><em>1 / 8</em></span><span class="cluster grow"><b class="on op">Output Preview</b><b class="on">Inspector</b></span></div>
    <div class="body with-side">
      <div class="paper scene seps-page"><span class="pl c"></span><span class="pl m"></span><span class="pl y"></span><span class="pl k"></span></div>
      <aside class="insp">
        <div class="insp-title">Separations</div>
        <div class="presets"><b class="all on">All</b><b class="proc">Process</b><b class="spots">Spots</b></div>
        <ul class="plates">
          <li data-plate="c" class="on"><i class="sw c"></i><span>Cyan</span><em>Process</em><b></b></li>
          <li data-plate="m" class="on"><i class="sw m"></i><span>Magenta</span><em>Process</em><b></b></li>
          <li data-plate="y" class="on"><i class="sw y"></i><span>Yellow</span><em>Process</em><b></b></li>
          <li data-plate="k" class="on"><i class="sw k"></i><span>Black</span><em>Process</em><b></b></li>
        </ul>
      </aside>
    </div>
  </div>
</div>
</article>

<article class="demo reveal" data-demo="boxes">
<h3>Page Boxes</h3>
<p>Media, Crop, Bleed, Trim and Art boxes drawn in distinct colours with sizes in millimetres.</p>
<div class="stage" aria-hidden="true">
  <div class="win">
    <div class="tb"><span class="cluster"><em>1 / 8</em></span><span class="cluster grow"><b class="on bx">Page Boxes</b><b class="on">Inspector</b></span></div>
    <div class="body">
      <div class="paper scene boxes-page">
        <span class="box media"><label>Media &nbsp; 303 &times; 216 mm</label></span>
        <span class="box bleed"><label>Bleed &nbsp; 303 &times; 216 mm</label></span>
        <span class="box crop"><label>Crop &nbsp; 297 &times; 210 mm</label></span>
        <span class="box trim"><label>Trim &nbsp; 297 &times; 210 mm</label></span>
        <span class="box art"><label>Art &nbsp; 287 &times; 200 mm</label></span>
      </div>
    </div>
  </div>
</div>
</article>

<article class="demo reveal preview-on" data-demo="output">
<h3>Output Preview</h3>
<p>Output preview: separations + overprint simulation (MuPDF)</p>
<div class="stage" aria-hidden="true">
  <div class="win">
    <div class="tb"><span class="cluster"><em>1 / 8</em></span><span class="cluster grow"><b class="op">Output Preview</b></span></div>
    <div class="body">
      <div class="paper scene out-page">
        <span class="pl c"></span><span class="pl m"></span><span class="pl y"></span><span class="pl k"></span>
        <span class="type">SOLID</span>
      </div>
      <div class="pill"><span class="flag">Output preview</span></div>
    </div>
  </div>
</div>
</article>

<article class="demo reveal done" data-demo="callas">
<h3>Callas</h3>
<p>Run a profile, then read Errors, Warnings, Info and Fixes applied.</p>
<div class="stage" aria-hidden="true">
  <div class="win">
    <div class="tb"><span class="cluster"><em>1 / 8</em></span><span class="cluster grow"><b class="on">Inspector</b></span></div>
    <div class="body callas-body">
      <aside class="insp wide">
        <div class="insp-title">Callas</div>
        <div class="runbar"><button type="button" tabindex="-1" class="run">Run</button><span class="status">Ready</span></div>
        <div class="bar"><i></i></div>
        <div class="results">
          <div class="insp-title">Results</div>
          <div class="pills"><span class="pe">Errors 0</span><span class="pw">Warnings 2</span><span class="pi">Info 1</span></div>
          <ul class="findings">
            <li class="w"><b>Warning</b> No output intent (no destination profile / print condition).</li>
            <li class="w"><b>Warning</b> No TrimBox (defaults to CropBox).</li>
            <li class="i"><b>Info</b> No PDF/X version declared (PDF 1.7).</li>
          </ul>
        </div>
      </aside>
    </div>
  </div>
</div>
</article>

</div>
</div>
</section>

<section class="section" id="keys">
<div class="wrap">
<div class="section-head reveal"><h2>Keyboard first</h2>
<p>Shortcuts built into Loupe. Nothing invented here &mdash; these are the ones in the app.</p></div>
<div class="keys reveal">
<div class="keyrow"><span>Open</span><kbd class="combo"><kbd class="key">&#8984;</kbd><kbd class="key">O</kbd></kbd></div>
<div class="keyrow"><span>Zoom in</span><kbd class="combo"><kbd class="key">&#8984;</kbd><kbd class="key">+</kbd></kbd></div>
<div class="keyrow"><span>Zoom out</span><kbd class="combo"><kbd class="key">&#8984;</kbd><kbd class="key">&minus;</kbd></kbd></div>
<div class="keyrow"><span>Actual size</span><kbd class="combo"><kbd class="key">&#8984;</kbd><kbd class="key">0</kbd></kbd></div>
<div class="keyrow"><span>Fit page</span><kbd class="combo"><kbd class="key">&#8984;</kbd><kbd class="key">9</kbd></kbd></div>
<div class="keyrow"><span>Fit width</span><kbd class="combo"><kbd class="key">&#8984;</kbd><kbd class="key">8</kbd></kbd></div>
<div class="keyrow"><span>Next page</span><kbd class="combo"><kbd class="key">&#8997;</kbd><kbd class="key">&#8984;</kbd><kbd class="key">&darr;</kbd></kbd></div>
<div class="keyrow"><span>Previous page</span><kbd class="combo"><kbd class="key">&#8997;</kbd><kbd class="key">&#8984;</kbd><kbd class="key">&uarr;</kbd></kbd></div>
<div class="keyrow"><span>Output preview</span><kbd class="combo"><kbd class="key">&#8679;</kbd><kbd class="key">&#8984;</kbd><kbd class="key">Y</kbd></kbd></div>
<div class="keyrow"><span>Page boxes</span><kbd class="combo"><kbd class="key">&#8679;</kbd><kbd class="key">&#8984;</kbd><kbd class="key">B</kbd></kbd></div>
<div class="keyrow"><span>Arrange pages</span><kbd class="combo"><kbd class="key">&#8997;</kbd><kbd class="key">&#8984;</kbd><kbd class="key">A</kbd></kbd></div>
<div class="keyrow"><span>Save box edits as a copy</span><kbd class="combo"><kbd class="key">&#8997;</kbd><kbd class="key">&#8984;</kbd><kbd class="key">S</kbd></kbd></div>
<div class="keyrow"><span>Run a pdfToolbox profile</span><kbd class="combo"><kbd class="key">&#8997;</kbd><kbd class="key">&#8984;</kbd><kbd class="key">R</kbd></kbd></div>
<div class="keyrow"><span>Export preflight report</span><kbd class="combo"><kbd class="key">&#8679;</kbd><kbd class="key">&#8984;</kbd><kbd class="key">E</kbd></kbd></div>
</div>
</div>
</section>

<section class="section" id="callas">
<div class="litho" aria-hidden="true"><span class="dots m"></span></div>
<div class="wrap split">
<div class="reveal">
<h2>callas pdfToolbox, built in</h2>
<p class="lede" style="margin-top:1rem;color:var(--dim)">Run your pdfToolbox profiles from the Callas tab and see the result straight away.</p>
</div>
<div class="reveal">
<ul class="ticks">
<li>Open <code>.kfpx</code> files or scan a folder. They are organised by type (profiles, fixups, process plans), by folder, or into your own groups.</li>
<li>Profiles run as checks and produce a report. Fixups and pdfToolbox 16 process plans produce a new PDF, which opens in its own window next to the original for a before and after view.</li>
<li>If a profile asks for variables, Loupe asks you for the values before it runs.</li>
<li>If a plan stops or skips a step, Loupe says which step and why.</li>
<li>The original is never changed. Results are written beside it, or to an output folder you choose.</li>
</ul>
<p class="note"><strong>You need your own pdfToolbox.</strong> callas pdfToolbox is a separate commercial product from callas software. It is not included with Loupe. Loupe finds an installed pdfToolbox command-line tool and needs a valid pdfToolbox licence to run profiles and fixups. Everything else in Loupe works without it.</p>
</div>
</div>
</section>

<section class="section" id="edit">
<div class="wrap">
<div class="section-head reveal"><h2>Small fixes, safely</h2>
<p>The Edit tab handles quick corrections without a round trip to the design app. Edits are queued and replayed from the original file, never applied in place.</p></div>
<div class="cards four reveal">{edit_cards}</div>
<div class="split" style="margin-top:2.5rem;align-items:center">
<div class="demo reveal" data-demo="compare" style="margin:0">
<div class="stage" aria-hidden="true">
  <div class="win compare-win">
    <div class="tb"><span class="cluster"><strong>Before / after</strong></span></div>
    <div class="body compare-body">
      <div class="pane"><em>Original (unchanged)</em><div class="paper scene small"><span class="pl c"></span><span class="pl m"></span><span class="pl y"></span><span class="pl k"></span><span class="swatch old"></span></div></div>
      <div class="pane"><em>Edited (preview)</em><div class="paper scene small"><span class="pl c"></span><span class="pl m"></span><span class="pl y"></span><span class="pl k"></span><span class="swatch new"></span><i class="outline"></i></div></div>
    </div>
    <ul class="summary">
      <li>Visible changes on 1 page: 1</li>
      <li>Page boxes unchanged.</li>
      <li>Output intent and PDF/X unchanged.</li>
      <li>Changed area on page 1: 24.0 &times; 8.0 mm (3.2% of the page), outlined in pink.</li>
    </ul>
  </div>
</div>
</div>
<div class="reveal">
<h3 style="font-weight:500;font-size:1.5rem;letter-spacing:-.03em">Preview &amp; compare before you save</h3>
<p style="color:var(--dim);margin-top:.7rem">A before and after sheet shows the original and the edited page side by side with the changed area outlined, and lists what changed: visible changes, new plates, whether page boxes, output intent and PDF/X are unchanged, and the file size.</p>
<p style="color:var(--dim);margin-top:.7rem">Everything is saved with <b>Save As&hellip;</b> into a new file. The original PDF is never changed.</p>
<p class="fine" style="margin-top:.8rem">Also in the app: an Arrange sidebar to reorder, rotate, delete and insert pages from other PDFs, also saved as a new file.</p>
</div></div>
</div>
</section>

<section class="section" id="install">
<div class="litho" aria-hidden="true">
  <span class="rosette small"><i class="c"></i><i class="m"></i><i class="y"></i></span>
  <span class="dots y"></span>
</div>
<div class="wrap">
<div class="section-head reveal"><h2>Download</h2></div>
<div class="download reveal">
<img src="/assets/img/loupe-icon-sm.webp" srcset="/assets/img/loupe-icon-sm.webp 1x, /assets/img/loupe-icon-sm-2x.webp 2x" width="180" height="180" alt="" loading="lazy">
<div>
<h3>Loupe 1.0.0 for Mac</h3>
<dl class="facts">
<dt>Version</dt><dd>1.0.0</dd>
<dt>Requires</dt><dd>macOS 26 or later</dd>
<dt>Processor</dt><dd>Apple silicon (M1 or later). Intel Macs are not supported.</dd>
<dt>Size</dt><dd>{DMG_SIZE} ({DMG_BYTES} bytes)</dd>
<dt>Format</dt><dd>Disk image (.dmg)</dd>
<dt>Signing</dt><dd>Ad-hoc signed, not notarised by Apple</dd>
</dl>
<div><a class="btn" href="{DMG_URL}" download>{DL_ICON}Download Loupe-1.0.0.dmg</a></div>
<p class="fine" style="margin:1.3rem 0 .4rem">SHA-256 checksum. Check it in Terminal with <code>shasum -a 256 Loupe-1.0.0.dmg</code>.</p>
<span class="hash">{DMG_SHA}</span>
</div></div>

<div id="first-launch" class="reveal" style="margin-top:3.2rem">
<h3 style="font-weight:500;font-size:1.4rem;letter-spacing:-.03em">First launch</h3>
<p style="color:var(--dim);max-width:46rem;margin-top:.7rem">Loupe is not notarised by Apple, so macOS will warn you the first time you open it. This is expected. To open it:</p>
<ol class="steps" style="max-width:46rem">
<li>Open the disk image and drag <b>Loupe</b> into your <b>Applications</b> folder.</li>
<li>In Applications, <b>right-click</b> (or Control-click) Loupe and choose <b>Open</b>, then click <b>Open</b> in the dialog.</li>
<li>If macOS only offers Done or Move to Bin, open <b>System Settings &rarr; Privacy &amp; Security</b>, scroll to the message about Loupe and click <b>Open Anyway</b>.</li>
</ol>
<p class="fine" style="margin-top:1rem">You only need to do this once. Only open software you trust: check the checksum above against the file you downloaded.</p>
</div>
</div>
</section>

<section class="section" id="licence">
<div class="wrap"><div class="prose reveal">
<h2>Licence &amp; credits</h2>
<p>Loupe &copy; 2026 Liam Baldwin. Loupe uses <a href="https://mupdf.com/" rel="noopener">MuPDF</a> by Artifex Software, which is licensed under the <a href="https://www.gnu.org/licenses/agpl-3.0.html" rel="noopener">GNU AGPL-3.0</a>. The corresponding source code for Loupe is available on request: <a href="{ISSUES}" rel="noopener">open an issue</a>. See the full <a href="/loupe/licences/">licences and credits</a>.</p>
<p>callas and pdfToolbox are products of callas software. Loupe is independent and is not affiliated with, or endorsed by, callas software or Artifex.</p>
</div></div>
</section>
'''

# ---------------- Licences ----------------
libs=[("MuPDF 1.27.2","Artifex Software","GNU AGPL-3.0"),("jbig2dec","Artifex Software","GNU AGPL-3.0"),
("FreeType","The FreeType Project","FreeType Licence / GPLv2"),("HarfBuzz","HarfBuzz authors","MIT"),
("libjpeg-turbo","libjpeg-turbo authors","BSD-style / IJG"),("OpenJPEG","OpenJPEG authors","BSD-2-Clause"),
("gumbo-parser","Google","Apache-2.0"),("Brotli","Google","MIT"),("Leptonica","Dan Bloomberg","BSD-2-Clause"),
("Tesseract","Tesseract authors","Apache-2.0"),("libarchive","libarchive authors","BSD-2-Clause"),
("OpenSSL libcrypto","OpenSSL project","Apache-2.0"),("Zstandard","Meta","BSD"),("LZ4","Yann Collet","BSD-2-Clause"),
("xz / liblzma","The Tukaani project","0BSD"),("libb2","BLAKE2 authors","CC0"),("libtiff","libtiff authors","libtiff licence"),
("libpng","libpng authors","libpng licence"),("WebP","Google","BSD"),("giflib","giflib authors","MIT"),("ICU","Unicode, Inc.","Unicode licence")]
rows="".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a,b,c in libs)
lic = f'''
<section class="section" style="padding-top:2rem">
<div class="litho" aria-hidden="true"><span class="dots c"></span><span class="dots m"></span></div>
<div class="wrap"><div class="prose">
<div class="page-title"><p class="kicker">Loupe 1.0.0</p><h1>Licences &amp; credits</h1></div>
<h2>Loupe</h2>
<p>Copyright © 2026 Liam Baldwin.</p>
<h2>MuPDF and the AGPL</h2>
<p>Loupe links <a href="https://mupdf.com/" rel="noopener">MuPDF</a> 1.27.2 (© Artifex Software, Inc.) for separations, overprint simulation, ink readout, analysis and saving page boxes. MuPDF is available under the <a href="https://www.gnu.org/licenses/agpl-3.0.html" rel="noopener">GNU Affero General Public License v3.0</a> or a commercial licence from Artifex. Loupe is distributed with MuPDF under the AGPL-3.0.</p>
<p><strong>Source code.</strong> The complete corresponding source code for the Loupe build you downloaded is available on request. Please <a href="{ISSUES}" rel="noopener">open an issue</a> and ask.</p>
<h2>callas pdfToolbox</h2>
<p>callas pdfToolbox is a separate commercial product from callas software. It is <strong>not</strong> part of Loupe and is not bundled with it. To run profiles and fixups from Loupe you need your own installed pdfToolbox command-line tool and a valid licence from callas software.</p>
<h2>Other libraries bundled in the app</h2>
<p>Loupe includes the following libraries inside the app bundle, copied from Homebrew when it was built. Each keeps its own licence. Apple’s SwiftUI, AppKit, PDFKit and CoreGraphics frameworks are used from macOS.</p>
</div></div>
<div class="wrap" style="margin-bottom:3rem"><div class="prose"><div class="table-wrap"><table><thead><tr><th>Library</th><th>Author</th><th>Licence</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="fine" style="margin-top:1rem">Product names are trademarks of their owners. Loupe is independent and not affiliated with or endorsed by callas software or Artifex.</p></div></div>
</section>
'''

nf = f'''
<section class="hero">
<div class="litho" aria-hidden="true"><span class="rosette"><i class="c"></i><i class="m"></i><i class="y"></i></span></div>
<p class="kicker">404</p>
<h1>Page not found</h1>
<p class="lede">That page does not exist.</p>
<div class="actions"><a class="btn" href="/">Go home</a></div>
</section>
'''

def write(p,s):
    p="public/"+p; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"w").write(s)
prepare_news_thumbs()
write("index.html",home_page())
write("news/index.html",news_page())
write("loupe/index.html",dark_page("loupe/index.html","Loupe: a PDF viewer for print production, for Mac","Loupe is a macOS PDF viewer for print production: separations, ink coverage, page boxes, fonts and callas pdfToolbox preflight. Download version 1.0.0 for Apple silicon.",loupe,"loupe",extra_js="/assets/loupe.js"))
write("loupe/licences/index.html",dark_page("loupe/licences/index.html","Loupe licences & credits","Licences and credits for Loupe, including MuPDF (AGPL-3.0) and the other bundled libraries.",lic,"lic",extra_js="/assets/loupe.js"))
write("404.html",dark_page("404.html","Page not found","Page not found.",nf,""))
print("ok")
