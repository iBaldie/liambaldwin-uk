#!/usr/bin/env python3
"""Generates the static pages. Run: python3 build.py  (outputs are committed; Netlify just serves the repo root).
News thumbnails are downloaded or generated at build time (needs Pillow) and written to public/assets/img/news/.
"""
import os, html, json, re, io, math, urllib.parse, urllib.request, urllib.error
from datetime import date
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SITE="https://liambaldwin.uk"
DMG_URL="https://github.com/iBaldie/liambaldwin-uk/releases/download/loupe-v1.1.0/Loupe-1.1.0.dmg"
DMG_BYTES="53,252,383"; DMG_SIZE="53.3 MB"
DMG_SHA="4030bf8fca489be3bfd9a67fc9a996d5644ec6ebffd086a6a5fc5c0e4fbf7025"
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
        # No usable article hero (no og:image; the page image is a wide logo), so the thumbnail is the real
        # Digital Printer Awards "dp" mark, cropped from the awards site's own logo (tools/brand/dp-awards-logo.png).
        "logo_file": "tools/brand/dp-awards-logo.png",
    },
]

# Experience page. Roles, dates and descriptions follow Liam's LinkedIn
# profile verbatim (captured 4 Dec 2026), except the CTO title change
# requested by Liam. Skills lines and attachments are omitted.
EXPERIENCE_INTRO = [
    "My journey in the print and technology industry began over 28 years ago, sparked by a fascination with computers and a family background in print.",
    "Starting as an apprentice at GH Graphics, I quickly moved from hands-on roles to technical leadership, eventually becoming a shareholder and director.",
    "Today, as CTO at Print Evolved, I leverage my technical foundation and strategic mindset to oversee product development and technology strategy at a group level.",
]
# LinkedIn title was "Group Technical Director"; Liam asked to show "Chief Technology Officer".
# LinkedIn About said "Technical Director at Print Evolved"; shown as "CTO at Print Evolved".
# Opening of the current role description: "As Group Technical Director and Shareholder" → "As CTO and Shareholder".
EXPERIENCE = [
    {
        "company": "Print Evolved Limited",
        "url": COMPANY_URL,
        "meta": "Full-time · 8 yrs",
        "roles": [
            {
                "title": "Chief Technology Officer",
                "dates": "Apr 2022 - Present · 4 yrs 9 mos",
                "location": "Royal Tunbridge Wells, England, United Kingdom · Hybrid",
                "paragraphs": [
                    "As CTO and Shareholder at Print Evolved, I oversee technology strategy and product development at a group level, working closely with multiple stakeholders, including executive leadership.",
                    "Following Print Evolved’s acquisition of VR Print, I led the consolidation of our management information systems and web-to-print platforms, creating a standardised and scalable infrastructure across our newly connected locations. This group-level role has enabled me to drive cross-functional alignment and improve operational efficiency, supporting Print Evolved’s growth objectives with unified, impactful technology solutions.",
                ],
            },
            {
                "title": "Head of Technical Services (VR Print Ltd)",
                "dates": "Jan 2019 - Mar 2022 · 3 yrs 3 mos",
                "location": "Tonbridge, England, United Kingdom",
                "paragraphs": [
                    "As Head of Technical Services and a shareholder at VR Print, I led a team responsible for IT infrastructure, MIS, workflow software, and customer-facing technology, focusing on enhancing efficiency, automation, and innovation. My role encompassed managing our software and technology roadmap and overseeing development to ensure alignment with business goals and customer needs. I spearheaded the migration from on-premises to a fully cloud-based Azure environment, significantly reducing our server footprint and creating a resilient, scalable platform. Additionally, I oversaw a fully automated integration with a high-volume client, enabling rapid, scalable growth during a critical period for our business.",
                    "During this time, I also worked on Pocket Memories and WowBooks, brands under the VR Print banner. For Pocket Memories, we developed an app utilising technology from Photobook.ai to produce affordable, quality photobooks quickly, enhancing customer engagement with a streamlined user experience. WowBooks, aimed at the publishing industry, leveraged VR Print’s capabilities for personalized print solutions, positioning us as a competitive provider in the publishing market.",
                ],
            },
        ],
    },
    {
        "company": "Kingsline Solutions Ltd",
        "url": "https://www.kingsline.net/",
        "employment": "Full-time",
        "roles": [
            {
                "title": "Technical Director",
                "dates": "2010 – Jan 2019",
                "location": "Heathfield, England, United Kingdom · On-site",
                "paragraphs": [
                    "As Technical Director at Kingsline Solutions, I played a pivotal role in transforming the business through automation, directly integrating with customer systems, and streamlining previously manual workflows. Joining initially as a tech consultant, I became a shareholder and director in 2014, where I led the company’s technological evolution, driving significant improvements in efficiency and scalability. By implementing fully automated processes, I helped increase turnover from £700k to £1.2 million without expanding the team, achieving sustainable growth and enhanced profitability.",
                    "In addition to my work at Kingsline, I co-founded Ballpark Apps as a side project in 2010. We developed GameTapp (later rebranded as Gamerami), one of the first fully native iPad apps, designed as a comprehensive video game resource with information on over 11,000 titles across 21 platforms. This project allowed me to expand my skills in product design, user experience, and mobile app development, and provided valuable insights into consumer technology and digital engagement.",
                ],
            },
        ],
    },
    {
        "company": "Océ",
        "employment": "Full-time",
        "roles": [
            {
                "title": "Account Manager, Digital Technology",
                "dates": "2008 – 2010",
                "location": "Brentwood, England, United Kingdom",
                "paragraphs": [
                    "At Océ, I specialised in selling production printing presses and software solutions to high-volume production print facilities. Driven by a desire to gain sales experience and broaden my career prospects, I sought this role to deepen my understanding of digital print technology and client-focused solutions. Working closely with clients across various industries, I tailored technology solutions to meet their specific production needs, providing comprehensive technical support to ensure seamless integration and operation. This role sharpened my skills in solution-based sales and account management, ultimately leading to an introduction to Kingsline, where I embarked on my first role in leadership and business ownership.",
                ],
            },
        ],
    },
    {
        "company": "Indicia Worldwide",
        "meta": "Full-time · 4 yrs 1 mo",
        "location": "Tonbridge, England, United Kingdom",
        "roles": [
            {
                "title": "System and Software Engineer (Charterhouse Print Management Ltd)",
                "dates": "2007 – 2008",
                "paragraphs": [
                    "Following the acquisition of IPS by Charterhouse, a multi-million-pound print management company, I joined the Software Engineering department as a System and Software Engineer. In this role, I focused on developing and enhancing customer platforms and Web-to-Print solutions for major clients, including Sony. Key projects included the Bravia and Alpha Camera portals and email broadcast platforms, which enabled efficient order management and streamlined processes across multiple channels.",
                    "I also contributed to the successful integration of systems following the merger, supporting the alignment of management information systems and customer platforms. Additionally, I worked on implementing EDI procurement solutions, integrating with industry-standard platforms like ARIBA and SAP, and ensuring compatibility with multi-carrier logistics systems, such as UPS and FedEx. This position enabled me to expand my technical expertise and play a role in driving Charterhouse’s capabilities in delivering innovative, scalable solutions for high-profile clients.",
                ],
            },
            {
                "title": "Pre Press and Systems Manager (Intelligent Print Solutions Ltd (IPS))",
                "dates": "2004 – 2007",
                "paragraphs": [
                    "At IPS, a print management company focused on delivering added value for clients, I began as PrePress and Systems Manager, where I focused on automating and streamlining the creation of print-ready PDFs for our network of print suppliers. My work in prepress automation improved efficiency, reduced manual handling, and ensured that our files met supplier requirements seamlessly. Over time, I transitioned into Web-to-Print technology, developing customer-facing solutions that streamlined order submissions and optimised workflows, strengthening our reputation for service innovation. This role was instrumental in building my skills in automation and setting the foundation for future work in integrated customer platforms and supplier collaborations.",
                ],
            },
        ],
    },
    {
        "company": "OLIVERS PRINTERS LIMITED",
        "employment": "Full-time",
        "roles": [
            {
                "title": "Pre Press and Studio Manager",
                "dates": "2000 – 2004",
                "location": "East Sussex, England, United Kingdom · On-site",
                "paragraphs": [
                    "As Pre Press and Studio Manager at Olivers Printers, I managed the preparation and optimisation of client artwork for print production, ensuring accuracy and quality across a range of projects. Working on the Mac, I utilised QuarkXPress, Adobe Photoshop, and Illustrator to prepare files, which I then sent to the plate-making department. To improve workflow efficiency and reduce errors, I implemented automation scripts, which streamlined repetitive tasks and enhanced productivity within the pre press process.",
                    "This role deepened my expertise in print production and automation, setting the foundation for my later work in workflow optimisation and technology-driven print solutions.",
                ],
            },
        ],
    },
    {
        "company": "GH Graphics (Hastings) Limited",
        "employment": "Full-time",
        "roles": [
            {
                "title": "Pre Press and Studio Mac Operator",
                "dates": "1997 – 2000",
                "location": "Hastings, England, United Kingdom · On-site",
                "paragraphs": [
                    "I began my career at GH Graphics as a PrePress and Studio Mac Operator, gaining foundational experience in print production, prepress preparation, and graphic design. Working with industry-standard tools like QuarkXPress, Adobe Photoshop, and Illustrator, I was responsible for document layout, colour correction, and file preparation for print. I introduced AppleScript automation to streamline repetitive tasks, improving efficiency and accuracy in the production workflow.",
                    "During this time, I also completed a City & Guilds apprenticeship in Graphic Design and Graphic Communications, achieving a 100% pass rate.",
                    "This role sparked my passion for technology-driven print solutions and laid the groundwork for my focus on automation and workflow optimisation in later roles.",
                ],
            },
        ],
    },
]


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

def make_file_logo_thumb(src, path):
    """The real brand mark from a saved source file (symbol only, cropped, not redrawn), on a white tile."""
    im = Image.open(src).convert("RGBA")
    flat = Image.new("RGB", im.size, (255, 255, 255))
    flat.paste(im, (0, 0), im)
    # crop to the "dp" symbol: the first block of non-white rows, above the year caption
    import numpy as np
    a = np.array(flat).astype(int)
    nonwhite = a.min(axis=2) < 235
    rows = np.where(nonwhite.any(axis=1))[0]
    end = rows[0]
    for y in rows[1:]:
        if y - end > 4:
            break
        end = y
    sym = nonwhite[: end + 1]
    cols = np.where(sym.any(axis=0))[0]
    mark = flat.crop((int(cols.min()), int(rows[0]), int(cols.max()) + 1, int(end) + 1))
    size = NEWS_THUMB_PX
    inner = int(round(size * 0.78))
    w, h = mark.size
    scale = inner / float(max(w, h))
    mark = mark.resize((max(1, int(round(w * scale))), max(1, int(round(h * scale)))), Image.Resampling.LANCZOS)
    tile = Image.new("RGB", (size, size), (255, 255, 255))
    tile.paste(mark, ((size - mark.size[0]) // 2, (size - mark.size[1]) // 2))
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
            if n.get("logo_file"):
                make_file_logo_thumb(n["logo_file"], dest)
                kind, detail = "logo", "real %s logo from %s" % (n.get("source") or "source", n["logo_file"])
            elif n.get("logo"):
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


def top_nav(current="", extra_class=""):
    cls = f' class="{extra_class}"' if extra_class else ""
    def item(href, label, key):
        cur = ' aria-current="page"' if current == key else ""
        return f'<a class="ul" href="{href}"{cur}><span>{label}</span></a>'
    return (
        f'<nav{cls} aria-label="Main">'
        f'{item("/experience/","Experience","experience")}'
        f'{item("/loupe/","Loupe","loupe")}</nav>'
    )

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
{THEME_HEAD}
<meta property="og:type" content="website"><meta property="og:site_name" content="Liam Baldwin">
<meta property="og:title" content="News — Liam Baldwin">
<meta property="og:description" content="News and press about Liam Baldwin, Loupe, Print Evolved and Kingsline.">
<meta property="og:url" content="{SITE}/news/"><meta property="og:image" content="{SITE}/assets/og-home.png">
<meta name="twitter:card" content="summary_large_image">
{FAVICONS}
<link rel="preload" href="/assets/fonts/space-grotesk-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/motion.css">
<link rel="stylesheet" href="/assets/home.css?v=3">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="shell">
<header class="top">
<a class="wordmark" href="/">Liam Baldwin</a>
<div class="top-r">{top_nav()}{THEME_TOGGLE}</div>
</header>
<main id="main" class="news-page">
<h1>News</h1>
<ol>{inner}</ol>
</main>
<footer class="bottom">
<nav class="links" aria-label="Footer">
<a class="ul" href="/"><span>Home</span></a>
<a class="ul" href="/experience/"><span>Experience</span></a>
<a class="ul" href="/loupe/"><span>Loupe</span></a>
<a class="ul" href="/news/" aria-current="page"><span>News</span></a>
</nav>
<p class="copy">© 2026 Liam Baldwin</p>
</footer>
</div>
</body>
</html>
"""


def paras(texts):
    return "".join(f"<p>{html.escape(t)}</p>" for t in texts)

def role_description(role):
    ps = role["paragraphs"]
    first = f'<div class="did">{paras(ps[:1])}</div>'
    if len(ps) == 1:
        return first
    rest = paras(ps[1:])
    return (
        first
        + '<details class="more">'
        + '<summary><span class="more-open">More</span><span class="more-close">Less</span></summary>'
        + f'<div class="rest">{rest}</div>'
        + "</details>"
    )

def company_name(co):
    name = html.escape(co["company"])
    if co.get("url"):
        name = f'<a href="{html.escape(co["url"])}" rel="noopener">{name}</a>'
    return name

def experience_roles():
    items = []
    for co in EXPERIENCE:
        roles = co["roles"]
        grouped = len(roles) > 1
        loc_company = html.escape(co["location"]) if co.get("location") else ""
        inner = []
        if grouped:
            meta = html.escape(co.get("meta") or "")
            heading = (
                f'<div class="company-line"><span class="co">{company_name(co)}</span>'
                f'<span class="years">{meta}</span></div>'
            )
            if loc_company:
                heading += f'<p class="loc">{loc_company}</p>'
            inner.append(heading)
            inner.append('<ol class="positions">')
            for role in roles:
                loc = f'<p class="loc">{html.escape(role["location"])}</p>' if role.get("location") else ""
                inner.append(
                    "<li>"
                    f'<div class="role-line"><span class="job">{html.escape(role["title"])}</span>'
                    f'<span class="years">{html.escape(role["dates"])}</span></div>'
                    f"{loc}{role_description(role)}</li>"
                )
            inner.append("</ol>")
        else:
            role = roles[0]
            emp = co.get("employment")
            loc_bits = []
            if role.get("location"):
                loc_bits.append(role["location"])
            if emp:
                loc_bits.append(emp)
            loc = f'<p class="loc">{html.escape(" · ".join(loc_bits))}</p>' if loc_bits else ""
            inner.append(
                f'<div class="role-line"><span class="co">{company_name(co)}</span>'
                f'<span class="sep" aria-hidden="true">·</span>'
                f'<span class="job">{html.escape(role["title"])}</span>'
                f'<span class="years">{html.escape(role["dates"])}</span></div>'
                f"{loc}{role_description(role)}"
            )
        items.append(f'<li>{"".join(inner)}</li>')
    return "".join(items)

def experience_page():
    intro = paras(EXPERIENCE_INTRO)
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Experience \u2014 Liam Baldwin</title>
<meta name="description" content="Experience \u2014 Liam Baldwin, Chief Technology Officer at Print Evolved.">
<link rel="canonical" href="{SITE}/experience/">
{THEME_HEAD}
<meta property="og:type" content="website"><meta property="og:site_name" content="Liam Baldwin">
<meta property="og:title" content="Experience \u2014 Liam Baldwin">
<meta property="og:description" content="Experience \u2014 Liam Baldwin, Chief Technology Officer at Print Evolved.">
<meta property="og:url" content="{SITE}/experience/"><meta property="og:image" content="{SITE}/assets/og-home.png">
<meta name="twitter:card" content="summary_large_image">
{FAVICONS}
<link rel="preload" href="/assets/fonts/space-grotesk-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/motion.css">
<link rel="stylesheet" href="/assets/home.css?v=3">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="shell">
<header class="top">
<a class="wordmark" href="/">Liam Baldwin</a>
<div class="top-r">{top_nav("experience")}{THEME_TOGGLE}</div>
</header>
<main id="main" class="experience-page">
<h1>Experience</h1>
<div class="lede">{intro}</div>
<ol class="roles">{experience_roles()}</ol>
</main>
<footer class="bottom">
<nav class="links" aria-label="Footer">
<a class="ul" href="/"><span>Home</span></a>
<a class="ul" href="/experience/" aria-current="page"><span>Experience</span></a>
<a class="ul" href="/loupe/"><span>Loupe</span></a>
<a class="ul" href="/news/"><span>News</span></a>
</nav>
<p class="copy">\u00a9 2026 Liam Baldwin</p>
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
{THEME_HEAD}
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
<link rel="stylesheet" href="/assets/home.css?v=4">
<script type="application/ld+json">{ld}</script>
</head>
<body class="home">
<a class="skip" href="#main">Skip to content</a>
<div class="shell">
<header class="top">
<a class="wordmark" href="/">Liam Baldwin</a>
<div class="top-r">{top_nav()}{THEME_TOGGLE}</div>
</header>
<main id="main" class="stage">
<h1 class="name"><span class="ln">Liam</span> <span class="ln">Baldwin</span></h1>
<p class="role">{ROLE_TITLE} at <a href="{COMPANY_URL}" rel="noopener"><em>{COMPANY}</em></a>.</p>
<p class="full-exp"><a class="ul" href="/experience/"><span>Full experience</span></a></p>
</main>
<footer class="bottom">
{now_playing()}
{news_section()}
<div class="meta">
<nav class="links" aria-label="Elsewhere">
{social_links()}
<a class="ul" href="/experience/"><span>Experience</span></a>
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

# Light / dark / system theme: set before first paint (inline script), toggle in every header.
THEME_HEAD = '<meta name="color-scheme" content="light dark">\n<meta name="theme-color" content="#000000" data-light="#ffffff" data-dark="#000000">\n<script>(function(){var d=document.documentElement,p,t;try{p=localStorage.getItem("theme")}catch(e){}if(p!=="light"&&p!=="dark")p="system";t=p==="system"?(window.matchMedia&&matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light"):p;d.setAttribute("data-theme-pref",p);d.setAttribute("data-theme",t);d.style.colorScheme=t;var m=document.querySelector(\'meta[name="theme-color"]\');if(m)m.setAttribute("content",t==="dark"?m.getAttribute("data-dark"):m.getAttribute("data-light"))})();</script>\n<link rel="stylesheet" href="/assets/theme.css?v=3">\n<script src="/assets/theme.js?v=3" defer></script>'
THEME_TOGGLE = '<div class="theme-toggle" role="group" aria-label="Theme"><button type="button" data-theme-set="light" aria-label="Light" aria-pressed="false" title="Light"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.5 12h-2M21.5 12h-2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/></svg></button><button type="button" data-theme-set="dark" aria-label="Dark" aria-pressed="false" title="Dark"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg></button><button type="button" data-theme-set="system" aria-label="System" aria-pressed="false" title="System"><svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="3" y="4.5" width="18" height="12" rx="1.5"/><path d="M9 20.5h6M12 16.5v4"/></svg></button></div>' + '<button type="button" class="theme-cycle" data-theme-cycle aria-label="Theme: System. Tap to switch to Light." title="Theme: System. Tap to switch to Light."><svg class="i-system" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><rect x="3" y="4.5" width="18" height="12" rx="1.5"/><path d="M9 20.5h6M12 16.5v4"/></svg><svg class="i-light" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.5 12h-2M21.5 12h-2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4"/></svg><svg class="i-dark" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg></button>'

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
{THEME_HEAD}
<meta property="og:type" content="website"><meta property="og:site_name" content="Liam Baldwin">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{canon}"><meta property="og:image" content="{SITE}{og}">
<meta name="twitter:card" content="summary_large_image">
{FAVICONS}
<link rel="preload" href="/assets/fonts/space-grotesk-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/motion.css">
<link rel="stylesheet" href="/assets/loupe.css?v=3">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="shell">
<header class="top">
<a class="wordmark" href="/">Liam Baldwin</a>
<div class="top-r">{top_nav(current, "main")}{THEME_TOGGLE}</div>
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
import sys
sys.path.insert(0, str(Path(__file__).parent / 'tools'))
from loupe_demos import demos_section

loupe = f'''
<section class="hero">
<div class="litho" aria-hidden="true">
  <span class="rosette"><i class="c"></i><i class="m"></i><i class="y"></i></span>
  <span class="dots c"></span><span class="dots m"></span>
</div>
<p class="kicker">Loupe for Mac &middot; Version 1.1.0</p>
<div class="hero-icon">
<img src="/assets/img/loupe-icon.webp" srcset="/assets/img/loupe-icon.webp 1x, /assets/img/loupe-icon-2x.webp 2x" width="352" height="352" alt="The Loupe app icon: a 10x loupe over a printed landscape, with colour dots in the lens, registration marks and a colour bar" fetchpriority="high">
</div>
<h1>Loupe</h1>
<p class="lede">A PDF viewer for print production. Look inside the file before it goes to press.</p>
<div class="actions">
<a class="btn" href="{DMG_URL}" download>{DL_ICON}Download for Mac <small>1.1.0 &middot; {DMG_SIZE}</small></a>
</div>
<p class="hint">Won&rsquo;t open the first time? <a href="#first-launch">Here&rsquo;s the one-line fix</a></p>
</section>

{demos_section()}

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
<h3>Loupe 1.1.0 for Mac</h3>
<dl class="facts">
<dt>Version</dt><dd>1.1.0</dd>
<dt>Requires</dt><dd>macOS 26 or later</dd>
<dt>Processor</dt><dd>Apple silicon (M1 or later). Intel Macs are not supported.</dd>
<dt>Size</dt><dd>{DMG_SIZE} ({DMG_BYTES} bytes)</dd>
<dt>Format</dt><dd>Disk image (.dmg)</dd>
<dt>Signing</dt><dd>Ad-hoc signed, not notarised by Apple</dd>
</dl>
<div><a class="btn" href="{DMG_URL}" download>{DL_ICON}Download Loupe-1.1.0.dmg</a></div>
<p class="fine" style="margin:1.3rem 0 .4rem">SHA-256 checksum. Check it in Terminal with <code>shasum -a 256 Loupe-1.1.0.dmg</code>.</p>
<span class="hash">{DMG_SHA}</span>
</div></div>

<div id="first-launch" class="reveal" style="margin-top:3.2rem">
<h3 style="font-weight:500;font-size:1.4rem;letter-spacing:-.03em">First launch</h3>
<p style="color:var(--dim);max-width:46rem;margin-top:.7rem">Loupe is not notarised by Apple, so after a web download macOS shows a &ldquo;Loupe&rdquo; Not Opened message saying Apple could not verify it. This is expected. To open it:</p>
<ol class="steps" style="max-width:46rem">
<li>Open the disk image and drag <b>Loupe</b> into your <b>Applications</b> folder.</li>
<li>Open <b>Terminal</b> (Applications &rarr; Utilities), paste this command and press Return:
<div class="cmd"><code id="quarantine-cmd">xattr -dr com.apple.quarantine /Applications/Loupe.app</code><button type="button" class="copy" hidden aria-label="Copy the command">Copy</button><span class="copied" role="status" aria-live="polite"></span></div></li>
<li>Open <b>Loupe</b> from Applications.</li>
</ol>
<p style="color:var(--dim);max-width:46rem;margin-top:1.1rem"><b style="color:var(--ink);font-weight:500">Prefer not to use Terminal?</b> Open Loupe once and click Done, then open <b>System Settings &rarr; Privacy &amp; Security</b>, scroll to the message about Loupe and click <b>Open Anyway</b>.</p>
<p class="fine" style="margin-top:1rem;max-width:46rem">The command removes the quarantine flag macOS puts on downloaded files, so Loupe opens normally. You only need to do this once. Only run it on software you trust: check the checksum above against the file you downloaded.</p>
</div>
</div>
</section>

<section class="section" id="licence">
<div class="wrap"><div class="prose reveal">
<h2>Licence &amp; credits</h2>
<p>Loupe &copy; 2026 Liam Baldwin. Loupe is open source, licensed under the <a href="https://www.gnu.org/licenses/agpl-3.0.html" rel="noopener">GNU AGPL-3.0</a> (or later). The source code is on GitHub: <a href="https://github.com/iBaldie/loupe" rel="noopener">github.com/iBaldie/loupe</a>. Loupe uses <a href="https://mupdf.com/" rel="noopener">MuPDF</a> by Artifex Software, also licensed under the GNU AGPL-3.0. See the full <a href="/loupe/licences/">licences and credits</a>.</p>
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
("libpng","libpng authors","libpng licence"),("WebP","Google","BSD"),("giflib","giflib authors","MIT"),
("GLib","GLib authors","GNU LGPL-2.1 or later"),("libintl (gettext)","Free Software Foundation","GNU LGPL-2.1 or later"),
("Graphite2","SIL International","MIT"),("PCRE2","University of Cambridge","BSD-3-Clause")]
rows="".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a,b,c in libs)
lic = f'''
<section class="section" style="padding-top:2rem">
<div class="litho" aria-hidden="true"><span class="dots c"></span><span class="dots m"></span></div>
<div class="wrap"><div class="prose">
<div class="page-title"><p class="kicker">Loupe 1.1.0</p><h1>Licences &amp; credits</h1></div>
<h2>Loupe</h2>
<p>Copyright © 2026 Liam Baldwin. Loupe is free software, licensed under the <a href="https://www.gnu.org/licenses/agpl-3.0.html" rel="noopener">GNU Affero General Public License v3.0 or later</a>. The source code is on GitHub at <a href="https://github.com/iBaldie/loupe" rel="noopener">github.com/iBaldie/loupe</a>.</p>
<h2>MuPDF and the AGPL</h2>
<p>Loupe links <a href="https://mupdf.com/" rel="noopener">MuPDF</a> 1.27.2 (© Artifex Software, Inc.) for separations, overprint simulation, ink readout, analysis and saving page boxes. MuPDF is available under the <a href="https://www.gnu.org/licenses/agpl-3.0.html" rel="noopener">GNU Affero General Public License v3.0</a> or a commercial licence from Artifex. Loupe is distributed with MuPDF under the AGPL-3.0.</p>
<p><strong>Source code.</strong> The complete corresponding source code for every Loupe release is at <a href="https://github.com/iBaldie/loupe" rel="noopener">github.com/iBaldie/loupe</a>, with a tag for each release (<a href="https://github.com/iBaldie/loupe/tree/loupe-v1.1.0" rel="noopener">loupe-v1.1.0</a>, <a href="https://github.com/iBaldie/loupe/tree/loupe-v1.0.0" rel="noopener">loupe-v1.0.0</a>). Each release download also has a source archive attached. The full licence texts of every bundled library are in <a href="https://github.com/iBaldie/loupe/blob/main/THIRD-PARTY-NOTICES.txt" rel="noopener">THIRD-PARTY-NOTICES.txt</a>.</p>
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

import re as _re
EXT_LINKS_CHANGED = 0
_A_TAG = _re.compile(r"<a\b([^>]*?)>", _re.I | _re.S)
def _externalise_tag(m):
    """Every link to another host opens in a new tab with rel=noopener noreferrer. Internal links are left alone."""
    global EXT_LINKS_CHANGED
    attrs = m.group(1)
    h = _re.search(r'\bhref\s*=\s*"(https?://([^/"?#:]+)[^"]*)"', attrs, _re.I)
    if not h or h.group(2).lower().removeprefix("www.") == "liambaldwin.uk" or _re.search(r'\sdownload\b', attrs, _re.I):
        return m.group(0)  # internal links and file downloads (the DMG button) are left alone
    new = attrs
    t = _re.search(r'\starget\s*=\s*"[^"]*"', new, _re.I)
    if t: new = new.replace(t.group(0), ' target="_blank"')
    else: new += ' target="_blank"'
    r = _re.search(r'\srel\s*=\s*"([^"]*)"', new, _re.I)
    toks = r.group(1).split() if r else []
    for tk in ("noopener", "noreferrer"):
        if tk not in toks: toks.append(tk)
    if r: new = new.replace(r.group(0), ' rel="%s"' % " ".join(toks))
    else: new += ' rel="%s"' % " ".join(toks)
    if new != attrs: EXT_LINKS_CHANGED += 1
    return "<a" + new + ">"

# ---------------- Recipes (unlisted: noindex, not in the sitemap, no links from the home page or nav) ----------------
# Each recipe is a data file recipes/<slug>.json; recipes/index.json lists the cards on /recipes/ (newest first).
# All recipe pages and the index are rendered from the shared templates below and the shared stylesheets
# public/assets/recipe.css and public/assets/recipes-index.css, so every recipe has the same layout,
# hero (the 4:3 photo sets the top-section height), metadata strip, light/dark mode and A4 print layout.
# To add a recipe: add recipes/<slug>.json, put its photo at public/recipes/<slug>/meal-clean.jpg,
# add the slug to recipes/index.json and run python3 build.py.
RECIPES_DIR = "recipes"
RECIPE_THEME_HEAD = THEME_HEAD.replace('content="#000000" data-light', 'content="#ffffff" data-light')
PRINT_ICON = ('<button type="button" class="print-btn" id="print-btn" aria-label="Print" title="Print"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M7 9V3.5h10V9"/><path d="M7 17H4.5v-7.5h15V17H17"/><path d="M7 14.5h10v6H7z"/></svg></button>')
RECIPE_GENERATED = "<!-- Generated by build.py from recipes/%s. Edit the data file, not this page. -->"

def _recipe_head(title, desc, css):
    return f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
{RECIPE_THEME_HEAD}
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/assets/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="stylesheet" href="{css}">
</head>
"""

def load_recipes():
    order = json.load(open(os.path.join(RECIPES_DIR, "index.json")))["order"]
    out = []
    for slug in order:
        r = json.load(open(os.path.join(RECIPES_DIR, slug + ".json")))
        if r.get("slug") != slug:
            raise SystemExit(f"recipes/{slug}.json: slug mismatch")
        out.append(r)
    return out

def _ings(items, indent):
    pad = " " * indent
    return f'{pad}<ul class="ings">\n' + "\n".join(f"{pad}  <li>{i}</li>" for i in items) + f"\n{pad}</ul>"

def _recipe_section(n, s):
    parts = [f'  <section class="sec">', f'    <span class="kicker">{n:02d}</span>', f'    <h2>{s["title"]}</h2>']
    if s.get("ingredients"):
        parts.append(_ings(s["ingredients"], 4))
    for g in s.get("groups", []):
        parts.append(f'    <span class="sub-kicker">{g["label"]}</span>')
        parts.append(_ings(g["ingredients"], 4))
    if s.get("steps"):
        parts.append('    <ol class="steps">')
        parts += [f'      <li>{st}</li>' for st in s["steps"]]
        parts.append('    </ol>')
    if s.get("method"):
        parts.append(f'    <p class="method">{s["method"]}</p>')
    parts.append('  </section>')
    return "\n".join(parts)

def recipe_page(r):
    slug = r["slug"]
    title_lines = "".join(f'<span class="ln">{t}</span>' for t in r["title_lines"])
    facts = ""
    if r.get("facts"):
        facts = '\n    <div class="facts">' + "".join(f'<span>{html.escape(k)} <b>{html.escape(v)}</b></span>' for k, v in r["facts"]) + "</div>"
    photo = ""
    if r.get("image"):
        pos = f' style="object-position:{r["image_position"]}"' if r.get("image_position") else ""
        photo = f'\n  <div class="photo"><img src="{r["image"]}" alt="{html.escape(r["image_alt"])}"{pos}></div>'
    sections = "\n\n".join(_recipe_section(i + 1, s) for i, s in enumerate(r["sections"]))
    ing_list = ""
    if r.get("ingredients_list"):
        cols = "".join('<ul class="ing-list">\n' + "\n".join(f"<li><span>{i}</span></li>" for i in col) + "\n</ul>" for col in r["ingredients_list"])
        ing_list = f"""
<section class="ingredients">
  <div class="ing-head"><h2>Ingredients</h2><span class="kicker">Serves {r["serves"]}</span></div>
  <div class="ing-cols">{cols}</div>
</section>
"""
    print_class = {"one-page": "print-one-page", "one-page-compact": "print-compact"}.get(r.get("print"), "print-two-page")
    return _recipe_head(r["title"], r["description"], "/assets/recipe.css?v=2") + f"""<body class="{print_class}">
{RECIPE_GENERATED % (slug + ".json")}
<div class="sheet">
<header class="top"><a class="wordmark" href="/">Liam Baldwin</a><span class="top-r">{PRINT_ICON}<span class="ul">Recipe</span>{THEME_TOGGLE}</span></header>

<section class="hero">
  <div>
    <span class="kicker">Serves {r["serves"]}</span>
    <h1 class="title">{title_lines}</h1>
    <p class="sub">{r["subtitle"]}</p>{facts}
  </div>{photo}
</section>

<div class="grid">
{sections}
</div>
{ing_list}
<div class="foot"><span>© 2026 Liam Baldwin</span><span>liambaldwin.uk</span></div>
</div>
<script>document.getElementById("print-btn").addEventListener("click",function(){{window.print()}});</script>
</body>
</html>
"""

def _recipe_card(r):
    slug = r["slug"]
    thumb = ""
    if r.get("image"):
        pos = f' style="object-position:{r["image_position"]}"' if r.get("image_position") else ""
        thumb = f'\n      <span class="thumb"><img src="/recipes/{slug}/{r["image"]}" alt="{html.escape(r["image_alt"])}" width="1152" height="864"{pos}></span>'
    return f"""  <li>
    <a class="entry" href="/recipes/{slug}/">{thumb}
      <span class="text">
        <span class="kicker">Serves {r["serves"]}</span>
        <span class="name">{html.escape(r["title"])}</span>
        <span class="sub">{r.get("index_subtitle", r["subtitle"])}</span>
      </span>
    </a>
  </li>"""

def recipes_index_page(recipes):
    cards = "\n".join(_recipe_card(r) for r in recipes)
    return _recipe_head("Recipes", "Recipes from Liam Baldwin.", "/assets/recipes-index.css?v=1") + f"""<body>
{RECIPE_GENERATED % "index.json"}
<div class="sheet">
<header class="top"><a class="wordmark" href="/">Liam Baldwin</a><span class="top-r"><span class="ul">Recipes</span>{THEME_TOGGLE}</span></header>

<section class="head">
  <h1 class="title">Recipes</h1>
</section>

<!--
  RECIPE LIST: generated from recipes/index.json and recipes/<slug>.json (newest first).
  Keep recipe pages unlisted: noindex, not in the sitemap, and no links from the home page or nav.
-->
<ul class="recipes">
{cards}
</ul>

<div class="foot"><span>© 2026 Liam Baldwin</span><span>liambaldwin.uk</span></div>
</div>
</body>
</html>
"""

def build_recipes():
    recipes = load_recipes()
    for r in recipes:
        write(f'recipes/{r["slug"]}/index.html', recipe_page(r))
    write("recipes/index.html", recipes_index_page(recipes))
    print("recipes:", ", ".join(r["slug"] for r in recipes))

def write(p,s):
    if p.endswith(".html"): s = _A_TAG.sub(_externalise_tag, s)
    p="public/"+p; os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"w").write(s)
prepare_news_thumbs()
write("index.html",home_page())
write("experience/index.html",experience_page())
write("news/index.html",news_page())
write("loupe/index.html",dark_page("loupe/index.html","Loupe: a PDF viewer for print production, for Mac","Loupe is a macOS PDF viewer for print production: separations, ink coverage, page boxes, fonts and callas pdfToolbox preflight. Download version 1.1.0 for Apple silicon.",loupe,"loupe",extra_js="/assets/loupe.js?v=2"))
write("loupe/licences/index.html",dark_page("loupe/licences/index.html","Loupe licences & credits","Licences and credits for Loupe, including MuPDF (AGPL-3.0) and the other bundled libraries.",lic,"lic",extra_js="/assets/loupe.js?v=2"))
write("404.html",dark_page("404.html","Page not found","Page not found.",nf,""))
print("ok; external links set to new tab:", EXT_LINKS_CHANGED)
build_recipes()
