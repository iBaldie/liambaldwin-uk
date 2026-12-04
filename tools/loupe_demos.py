"""HTML for the /loupe/ demo cards. Each card is a cropped section of Loupe's real UI, rebuilt in HTML/CSS and
animated by assets/loupe.js. Numbers are examples, computed from the pre-rendered demo page (tools/make_demo_plates.py)."""
import json, html
from pathlib import Path

D = json.load(Path(__file__).with_name("demo_points.json").open())
IMG = "/assets/img/"
P3 = D["points"][2]  # fixed readout used in static plate rows

def ic(name, cls="ic"):
    return f'<svg class="{cls}" viewBox="0 0 16 16" aria-hidden="true"><use href="#i-{name}"/></svg>'

SPRITE = """<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>
<symbol id="i-sideL" viewBox="0 0 16 16"><rect x="2" y="3" width="12" height="10" rx="2.2"/><path d="M6 3v10"/></symbol>
<symbol id="i-sideR" viewBox="0 0 16 16"><rect x="2" y="3" width="12" height="10" rx="2.2"/><path d="M10 3v10"/></symbol>
<symbol id="i-doc" viewBox="0 0 16 16"><path d="M4 2h5l3 3v9H4z"/><path d="M9 2v3h3"/></symbol>
<symbol id="i-stack" viewBox="0 0 16 16"><rect x="3" y="5" width="10" height="8" rx="1.5"/><path d="M5 3h6"/></symbol>
<symbol id="i-book" viewBox="0 0 16 16"><path d="M2 4h5.5v9H2zM8.5 4H14v9H8.5z"/></symbol>
<symbol id="i-two" viewBox="0 0 16 16"><rect x="2.5" y="3" width="4.5" height="10" rx="1"/><rect x="9" y="3" width="4.5" height="10" rx="1"/></symbol>
<symbol id="i-grid" viewBox="0 0 16 16"><rect x="2.5" y="2.5" width="4.5" height="4.5" rx="1"/><rect x="9" y="2.5" width="4.5" height="4.5" rx="1"/><rect x="2.5" y="9" width="4.5" height="4.5" rx="1"/><rect x="9" y="9" width="4.5" height="4.5" rx="1"/></symbol>
<symbol id="i-minus" viewBox="0 0 16 16"><circle cx="7" cy="7" r="4.6"/><path d="M5 7h4M10.4 10.4L14 14"/></symbol>
<symbol id="i-plus" viewBox="0 0 16 16"><circle cx="7" cy="7" r="4.6"/><path d="M5 7h4M7 5v4M10.4 10.4L14 14"/></symbol>
<symbol id="i-fit" viewBox="0 0 16 16"><circle cx="7" cy="7" r="4.6"/><path d="M5.3 5.3h3.4v3.4H5.3zM10.4 10.4L14 14"/></symbol>
<symbol id="i-up" viewBox="0 0 16 16"><path d="M4 10l4-4 4 4"/></symbol>
<symbol id="i-dn" viewBox="0 0 16 16"><path d="M4 6l4 4 4-4"/></symbol>
<symbol id="i-half" viewBox="0 0 16 16"><circle cx="8" cy="8" r="5.4"/><path d="M8 2.6a5.4 5.4 0 0 1 0 10.8z" fill="currentColor"/></symbol>
<symbol id="i-boxes" viewBox="0 0 16 16"><rect x="2.5" y="3" width="11" height="10" rx="1.6" stroke-dasharray="2 1.6"/><rect x="5" y="5.4" width="6" height="5.2" rx=".8"/></symbol>
<symbol id="i-crop" viewBox="0 0 16 16"><path d="M5 2v9h9M2 5h9v9"/></symbol>
<symbol id="i-layers" viewBox="0 0 16 16"><path d="M8 2.2l5.8 3L8 8.2l-5.8-3zM2.2 8L8 11l5.8-3M2.2 10.8L8 13.8l5.8-3"/></symbol>
<symbol id="i-drop" viewBox="0 0 16 16"><path d="M8 2.2s4 4.4 4 7a4 4 0 0 1-8 0c0-2.6 4-7 4-7z"/></symbol>
<symbol id="i-cross" viewBox="0 0 16 16"><circle cx="8" cy="8" r="4.6"/><path d="M8 1.6v3M8 11.4v3M1.6 8h3M11.4 8h3"/></symbol>
<symbol id="i-warn" viewBox="0 0 16 16"><path d="M8 2.4l6 10.6H2z"/><path d="M8 6.6v3M8 11.3v.1"/></symbol>
<symbol id="i-info" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6"/><path d="M8 7.2v3.6M8 5v.1"/></symbol>
<symbol id="i-check" viewBox="0 0 16 16"><circle cx="8" cy="8" r="6"/><path d="M5.4 8.2l1.9 1.9 3.4-3.7"/></symbol>
<symbol id="i-eyeoff" viewBox="0 0 16 16"><path d="M2 8s2.2-4 6-4 6 4 6 4-2.2 4-6 4-6-4-6-4zM3 13L13 3"/></symbol>
<symbol id="i-folder" viewBox="0 0 16 16"><path d="M2 4.6h4l1.4 1.6H14v6.6H2z"/></symbol>
<symbol id="i-gear" viewBox="0 0 16 16"><circle cx="8" cy="8" r="2.2"/><path d="M8 2v1.8M8 12.2V14M2 8h1.8M12.2 8H14M3.8 3.8l1.3 1.3M10.9 10.9l1.3 1.3M12.2 3.8l-1.3 1.3M5.1 10.9l-1.3 1.3"/></symbol>
<symbol id="i-swap" viewBox="0 0 16 16"><path d="M3 5.5h9l-2-2M13 10.5H4l2 2"/></symbol>
<symbol id="i-pick" viewBox="0 0 16 16"><path d="M3 3l4 10 1.6-4.2L13 7.2z"/></symbol>
<symbol id="i-trash" viewBox="0 0 16 16"><path d="M3.5 4.5h9M6 4.5V3h4v1.5M5 4.5l.5 8.5h5l.5-8.5"/></symbol>
<symbol id="i-rot" viewBox="0 0 16 16"><path d="M13 8a5 5 0 1 1-1.6-3.7M13 2.5v2.4h-2.4"/></symbol>
<symbol id="i-ins" viewBox="0 0 16 16"><rect x="3" y="3" width="8" height="10" rx="1.4"/><path d="M13 6v4M11 8h4"/></symbol>
<symbol id="i-play" viewBox="0 0 16 16"><path d="M5 3.5l7 4.5-7 4.5z" fill="currentColor"/></symbol>
<symbol id="i-fix" viewBox="0 0 16 16"><path d="M3.5 12.5l6-6M9 3l1.4 2.6L13 7l-2.6 1.4L9 11 7.6 8.4 5 7l2.6-1.4z"/></symbol>
</defs></svg>"""

PLATES = [
    ("c", "Cyan", "Process", "", "plate-c"),
    ("m", "Magenta", "Process", "", "plate-m"),
    ("y", "Yellow", "Process", "", "plate-y"),
    ("k", "Black", "Process", "", "plate-k"),
    ("violet", "Violet", "Spot", "DeviceN \u2192 DeviceCMYK C25 M55 Y0 K0", "plate-violet"),
    ("orange", "Orange", "Spot", "DeviceN \u2192 DeviceCMYK C0 M42 Y93 K0", "plate-orange"),
]

def sw(on=True, key=""):
    k = f' data-sw="{key}"' if key else ""
    return f'<i class="sw{"" if on else " off"}"{k}></i>'

def plate_rows():
    out = []
    for key, name, badge, sub, _ in PLATES:
        cov = D["means"][key]
        sub_t = sub + (f" \u00b7 {cov:.2f} %" if sub else f"Coverage {cov:.2f} %")
        pct = round(P3["v"][key])
        out.append(
            f'<div class="plate" data-plate="{key}"><i class="chip c-{key}">{ic("eyeoff","ic eo") if key=="violet" else ""}</i>'
            f'<div class="pn"><b>{name}</b><em class="bdg {badge.lower()}">{badge}</em><small>{sub_t}</small></div>'
            f'<span class="pc">{pct}%</span>{sw(True)}</div>')
    return "".join(out)

def page(kind="rgb", extra="", cls=""):
    return f'<div class="pg {cls}"><img src="{IMG}demo-page-{kind}.webp" alt="" width="960" height="600" loading="lazy" decoding="async">{extra}</div>'

def poster(text="12 May 2026"):
    return f'<div class="poster"><b>Summer launch</b><span class="pdate">{text}</span></div>'

def tabs(active):
    names = ["Separations", "Boxes", "Fonts", "Preflight", "Callas", "Edit"]
    return '<div class="seg tabs">' + "".join(f'<b class="{"on" if n==active else ""}">{n}</b>' for n in names) + "</div>"

def card(kind, title, caption, ui, cls="", data=""):
    return (f'<article class="dcard {cls} reveal" data-demo="{kind}" {data}>'
            f'<div class="dui" aria-hidden="true"><div class="app">{ui}<i class="ptr"></i></div></div>'
            f'<div class="dcap"><h3>{title}</h3><p>{caption}</p></div></article>')

def gh(icon, label):
    return f'<div class="gh">{ic(icon)}<span>{label}</span></div>'

# ---------- cards ----------
def c_toolbar():
    ui = f'''<div class="win">
<div class="tbar"><span class="lights"><i></i><i></i><i></i></span><span class="tb-ic">{ic("sideL")}</span>
<span class="tb-pill pgno" data-tb="pg">1 / 12</span>
<span class="tb-title"><b>sample-business-cards.pdf</b><small>12 pages \u00b7 PDF 1.4 \u00b7 CMYK + 2 spots</small></span>
<span class="tb-group views"><span class="on">{ic("doc")}</span><span>{ic("stack")}</span><span>{ic("two")}</span><span>{ic("book")}</span></span>
<span class="tb-pill zoom">{ic("minus")}<em data-tb="zm">153 %</em>{ic("plus")}</span>
<span class="tb-sp"></span>
<span class="tb-group nav"><span>{ic("up")}</span><span>{ic("dn")}</span></span>
<span class="tb-group"><span data-tb="op">{ic("half")}</span><span data-tb="bx">{ic("boxes")}</span><span>{ic("crop")}</span><span class="on">{ic("sideR")}</span></span></div>
<div class="wbody"><div class="thumbs">
<i class="th on" style="background-position:0 0"></i><i class="th" style="background-position:100% 30%"></i><i class="th" style="background-position:30% 100%"></i><i class="th" style="background-position:100% 100%"></i></div>
<div class="stagepg"><div class="pgwrap" data-tb="page">{page("rgb", '<div class="stack">' + "".join(f'<img class="pl" src="{IMG}demo-{p[4]}.webp" alt="" loading="lazy" decoding="async">' for p in PLATES) + '</div>' + '<div class="bxs"><i class="b-trim"></i><i class="b-bleed"></i></div>')}</div>
<div class="statpill">Page <span data-tb="pg2">1</span> of 12 \u00b7 Trim 90.00 \u00d7 54.00 mm</div></div></div>
</div>'''
    return card("toolbar", "Toolbar", "Previous Page, Next Page, zoom, Fit Page, Output Preview, Page Boxes and Inspector.", ui)

def c_seps():
    stack = "".join(f'<img class="pl" data-pl="{p[0]}" src="{IMG}demo-{p[4]}.webp" alt="" loading="lazy" decoding="async">' for p in PLATES)
    ui = f'''{page("rgb", f'<div class="stack" data-stack>{stack}</div>', "seps-pg")}
<div class="panel">{tabs("Separations")}
<div class="ptitle">Separations</div>
<div class="grp">{gh("half","Output preview")}<div class="r2"><div><b>Simulate separations &amp; overprint</b><small>MuPDF 1.27.2 \u00b7 CMYK + spot channels</small></div>{sw(True,"sim")}</div></div>
<div class="grp">{gh("layers","Plates \u00b7 page 1")}{plate_rows()}
<div class="btns"><b class="on" data-preset="all">All</b><b data-preset="proc">Process</b><b data-preset="spots">Spots</b></div></div></div>'''
    return card("seps", "Separations", "An output preview rendered by MuPDF into CMYK plus one channel for every spot colour. Each plate has its own toggle, with All, Process and Spots presets.", ui)

def c_ink():
    p0 = D["points"][0]
    ui = f'''{page("sim", f'<img class="over" src="{IMG}demo-overlimit.webp" alt="" loading="lazy" decoding="async"><i class="xh"></i><div class="statpill hov" data-ink="pill"></div>', "ink-pg")}
<div class="panel"><div class="ptitle">Separations</div>
<div class="grp">{gh("drop","Total area coverage")}
<div class="big"><strong>{D["pageMax"]}%</strong><em>page max</em><span class="lim ok" data-ink="status">{ic("check")}Within limit</span></div>
<div class="gauge"><i style="left:{D["pageMax"]/4:.1f}%"></i></div>
<div class="r3"><span>Limit</span><span class="fld" data-ink="limit">300</span><span>%</span><span class="stp">{ic("up")}{ic("dn")}</span><span class="sp"></span><span>Highlight</span>{sw(False,"hl")}</div>
<div class="fineline" data-ink="exceeds"></div></div>
<div class="grp">{gh("cross","Under cursor")}<div class="fineline" data-ink="where"></div><div data-ink="bars"></div><div class="fineline" data-ink="zeros"></div><div class="tot"><span>Total ink (TAC)</span><b data-ink="tac"></b></div></div></div>'''
    data = "data-ink-data='" + json.dumps({"limit": 160, "pageMax": D["pageMax"], "over": D["overFrac"], "points": D["points"]}, separators=(",", ":")) + "'"
    return card("ink", "Ink readout &amp; TAC", "The ink percentage of every plate under the pointer, the total ink, and the page\u2019s maximum total area coverage against a limit you set (300 % by default).", ui, data=data)

def box_group(icon_cls, name, size, vals):
    f = "".join(f'<span class="fl"><small>{l}</small><em data-bv="{name}{i}">{v}</em></span>' for i, (l, v) in enumerate(zip(["Left", "Bottom", "Right", "Top"], vals)))
    return f'<div class="grp bgrp" data-box="{name}"><div class="bh"><i class="bsw {icon_cls}"></i><b>{name}</b><span data-bsize="{name}">{size}</span><i class="ck on"></i></div><div class="bf">{f}</div></div>'

def c_boxes():
    labels = ('<div class="blabels"><span class="l-trim" data-bl="Trim">Trim  90.00 \u00d7 54.00 mm</span><span class="l-bleed">Bleed  94.00 \u00d7 58.00 mm</span>'
              '<span class="l-media">Media  96.00 \u00d7 60.00 mm</span><span class="l-crop">Crop  93.00 \u00d7 57.00 mm</span><span class="l-art">Art  84.00 \u00d7 48.00 mm</span></div>')
    boxes = ('<div class="bxs"><i class="b b-media"></i><i class="b b-crop"></i><i class="b b-bleed"></i><i class="b b-trim"></i><i class="b b-art"></i></div>')
    ui = f'''{page("rgb", boxes + labels, "boxes-pg")}
<div class="panel">{tabs("Boxes")}<div class="ptitle">Boxes</div>
<div class="grp">{gh("crop","Editing")}<div class="r2 s"><b>Show boxes on canvas</b>{sw(True,"show")}</div><div class="r2 s"><b>Drag edges on canvas</b>{sw(True,"drag")}</div></div>
{box_group("media","MediaBox","96.00 \u00d7 60.00 mm",["0.00","0.00","96.00","60.00"])}
{box_group("crop","CropBox","93.00 \u00d7 57.00 mm",["1.50","1.50","94.50","58.50"])}
{box_group("bleed","BleedBox","94.00 \u00d7 58.00 mm",["1.00","1.00","95.00","59.00"])}
{box_group("trim","TrimBox","90.00 \u00d7 54.00 mm",["3.00","3.00","93.00","57.00"])}
{box_group("art","ArtBox","84.00 \u00d7 48.00 mm",["6.00","6.00","90.00","54.00"])}</div>'''
    return card("boxes", "Page boxes", "Media, Crop, Bleed, Trim and Art boxes in distinct colours, with sizes in millimetres. Edit them in mm or drag them on the page, then save a copy.", ui)

FONTS = [
    ("RPTVVK+", "Free3of9Regular", "TrueType", "WinAnsiEncoding \u00b7 obj 45 \u00b7 TT0", "ok", 1),
    ("RPTVVK+", "Helvetica", "TrueType", "WinAnsiEncoding \u00b7 obj 72 \u00b7 TT1", "ok", 1),
    ("RPTVVK+", "ChubbPublicoBold70", "TrueType", "WinAnsiEncoding \u00b7 obj 54 \u00b7 TT2", "ok", 1),
    ("RPTVVK+", "ChubbPublicoRegular70", "TrueType", "WinAnsiEncoding \u00b7 obj 50 \u00b7 TT3", "ok", 1),
    ("RPTVVK+", "ChubbPublicoMedium70", "TrueType", "WinAnsiEncoding \u00b7 obj 61 \u00b7 TT4", "ok", 2),
    ("", "Univers-Light", "Type 1", "StandardEncoding \u00b7 obj 88 \u00b7 F7", "miss", 2),
]

def font_rows():
    out = []
    for pre, name, typ, sub, st, scope in FONTS:
        chips = f'<em class="ch tt">{typ}</em>' + ('<em class="ch em">Embedded</em><em class="ch ss">Subset</em>' if st == "ok" else '<em class="ch ms">Missing</em>')
        icon = ic("check", "ic ok") if st == "ok" else ic("warn", "ic wn")
        out.append(f'<div class="frow s{scope}" data-fs="{scope}">{icon}<div><div class="fn"><span>{pre}</span><b>{name}</b></div><div class="fc">{chips}</div><small>{sub}</small></div></div>')
    return "".join(out)

def c_fonts():
    ui = f'''{page("rgb", poster("12 May 2026"), "fonts-pg")}
<div class="panel">{tabs("Fonts")}<div class="ptitle">Fonts</div>
<div class="seg two"><b class="on" data-fscope="page">Page 2</b><b data-fscope="doc">Whole document</b></div>
<div class="chips"><em class="ch g" data-fc="n">4 fonts</em><em class="ch g" data-fc="e">4 embedded</em><em class="ch g" data-fc="s">4 subset</em><em class="ch g" data-fc="m">0 missing</em></div>
<div class="flist">{font_rows()}</div></div>'''
    return card("fonts", "Fonts", "Per page or whole document: font name, type, whether it is embedded, subset or missing, plus encoding, object number and the pages it is used on.", ui)

FINDINGS = [
    ("warn", "Output intent", "No output intent (no destination profile / print condition)."),
    ("warn", "Boxes \u00b7 p1\u201312", "Bleed is only 1.50 mm (minimum 3.0 mm)."),
    ("warn", "Images \u00b7 p1", "1 RGB image at 142 effective ppi (below 150)."),
    ("info", "PDF/X", "No PDF/X version declared (PDF 1.4)."),
    ("info", "Spot colour", "Violet: DeviceN, alternate DeviceCMYK \u2248 C24.6 M55.1 Y0.0 K0.0; pages 1\u201312."),
    ("ok", "Fonts", "All 5 font(s) embedded."),
]

def c_preflight():
    rows = "".join(f'<div class="fnd {k}">{ic({"warn":"warn","info":"info","ok":"check"}[k],"ic")}<div><small>{h}</small><span>{t}</span></div></div>' for k, h, t in FINDINGS)
    ui = f'''{page("rgb", '<i class="pfbox"></i>', "pf-pg")}
<div class="panel">{tabs("Preflight")}<div class="ptitle">Preflight</div>
<div class="tiles"><div class="tile e">{ic("warn","ic")}<b data-pf="e">0</b><small>Errors</small></div><div class="tile w">{ic("warn","ic")}<b data-pf="w">3</b><small>Warnings</small></div><div class="tile i">{ic("info","ic")}<b data-pf="i">2</b><small>Info</small></div></div>
<div class="grp">{gh("check","Findings")}<div class="fnds">{rows}</div></div></div>'''
    return card("preflight", "Preflight", "Spot colours and alternates, overprint, image resolution, output intent, PDF/X, rich black, hairlines, bleed and box sanity, RGB images and non-embedded fonts.", ui)

def c_reports():
    base = "sample-business-cards"
    ui = f'''<div class="finder">
<div class="fbar"><span class="lights"><i></i><i></i><i></i></span><b>Print jobs</b><span class="fexp" data-rp="exp">{ic("doc")}Export preflight report <kbd>\u21e7\u2318E</kbd></span></div>
<div class="fhead"><span>Name</span><span>Kind</span><span>Size</span></div>
<div class="frows">
<div class="fr base"><span class="fi pdf">PDF</span><b>{base}.pdf</b><em>PDF document</em><em>1.2 MB</em></div>
<div class="fr new" data-rp="1"><span class="fi html">HTML</span><b>{base}-report.html</b><em>HTML document</em><em>14 KB</em></div>
<div class="fr new" data-rp="2"><span class="fi pdf">PDF</span><b>{base}-report.pdf</b><em>PDF document \u00b7 A4</em><em>38 KB</em></div>
<div class="fr new" data-rp="3"><span class="fi json">JSON</span><b>{base}-report.json</b><em>JSON document</em><em>6 KB</em></div>
<div class="fr ghost"><span class="fi pdf">PDF</span><b>invoice-test.pdf</b><em>PDF document</em><em>59 KB</em></div>
</div><div class="fstat" data-rp="stat">3 report files written next to the PDF</div></div>'''
    return card("reports", "Reports", "Export an HTML report, a paginated A4 PDF and a JSON file next to the PDF. The app also carries a small command-line helper, <code>ppvcli</code>.", ui, "wide1")

def c_arrange():
    th = "".join(f'<div class="ath" data-ap="{i}"><i class="pic" style="background-position:{pos}"></i><small>{i}</small></div>' for i, pos in [(1, "0 0"), (2, "100% 30%"), (3, "30% 100%"), (4, "70% 60%")])
    ui = f'''<div class="arr"><div class="asb"><div class="atools"><span>{ic("rot")}</span><span>{ic("trash")}</span><span>{ic("ins")}</span></div>
<div class="alist">{th}<div class="ath add" data-ap="n"><i class="pic" style="background-position:50% 100%"></i><small>5 <em class="bdg spot">from insert-me p1</em></small></div></div>
<div class="afoot"><small data-ap="stat">0 deleted, 0 inserted, 0 turned</small><div class="abtns"><b class="pri" data-ap="save">Save As\u2026</b><b>Cancel</b></div><small class="dim">The original file is never changed.</small></div></div>
{page("rgb", '<div class="statpill">Page 1 of 5 \u00b7 Trim 90.00 \u00d7 54.00 mm</div>', "arr-pg")}</div>'''
    return card("arrange", "Arrange pages", "An Arrange sidebar to reorder, rotate, delete and insert pages from other PDFs, saved as a new file.", ui)

def c_find():
    ui = f'''{page("rgb", poster("12 May 2026"), "find-pg")}
<div class="panel">{tabs("Edit")}<div class="ptitle">Edit</div>
<div class="grp">{gh("doc","Edit session")}<div class="sess" data-fr="sess"><small class="empty">No edits yet. Add one below; each is replayed from the original when you preview or save.</small></div>
<div class="btns2"><b>Preview &amp; Compare</b><b>Save As\u2026</b></div></div>
<div class="grp">{gh("pick","Find &amp; replace text")}
<div class="lbl">Find</div><div class="inp" data-fr="find"></div><div class="lbl">Replace with</div><div class="inp" data-fr="repl"></div>
<div class="r2 s"><b>All pages</b>{sw(True,"")}<b class="add" data-fr="add">Add replacement</b></div>
<div class="stat g" data-fr="stat"></div></div></div>'''
    return card("find", "Find &amp; replace text", "For small fixes such as a typo or a date. If the embedded font is missing a character, Loupe adds it from the same font installed on your Mac, or the closest match, and tells you which one it used.", ui)

def c_recolour():
    blocks = '<i class="blk orange" data-sq="o"></i><i class="blk blue" data-sq="b"></i><i class="blk line"></i>'
    ui = f'''{page("rgb", poster("12 May 2026") + blocks, "rc-pg")}
<div class="panel">{tabs("Edit")}<div class="ptitle">Edit</div>
<div class="grp">{gh("pick","Pick &amp; recolour")}<div class="r2 s"><span class="cbx on"></span><b>Click an object on the page to select it</b></div>
<div class="fineline" data-rc="sel">No object selected.</div>
<div class="seg two sm"><b>Spot</b><b class="on">CMYK</b><b>RGB</b><b>Gray</b></div>
<div class="inp" data-rc="name">PANTONE 485 C</div>
<div class="alt"><span class="fld" data-rc="a0">0</span><span class="fld" data-rc="a1">95</span><span class="fld" data-rc="a2">100</span><span class="fld" data-rc="a3">0</span></div></div>
<div class="grp">{gh("swap","Swap colour (whole document)")}<div class="lbl">From</div><div class="inp" data-rc="from">Orange</div><div class="lbl">To</div><div class="inp" data-rc="to">New Spot</div>
<div class="r2 s"><b class="add" data-rc="swap">Add swap</b></div></div>
<div class="grp">{gh("drop","Convert to CMYK")}<div class="r2 s"><span class="cbx on"></span><b>Keep spot colours</b></div></div></div>'''
    return card("recolour", "Swap, convert &amp; recolour", "Swap a colour across the whole document or one page, convert RGB and grey to CMYK (spot colours are kept by default), or click an object on the page to recolour its fill or stroke.", ui)

def c_compare():
    def pane(label, new):
        return f'<div class="pane"><small>{label}</small>{page("rgb", poster("21 May 2026" if new else "12 May 2026") + "<i class=\"outl\"></i>", "cmp-pg")}</div>'
    ui = f'''<div class="sheet"><div class="sh-t">Before / after</div><div class="panes">{pane("Original (unchanged)", False)}{pane("Edited (preview)", True)}</div>
<ul class="sum"><li>Visible changes on 1 page: 1</li><li>New plates: none</li><li>Page boxes unchanged.</li><li>Output intent and PDF/X unchanged.</li><li>File size 1.2 MB \u2192 1.2 MB.</li><li>Changed area on page 1: 24.0 \u00d7 8.0 mm (3.2% of the page), outlined in pink.</li></ul>
<div class="sh-b"><b>Close</b><b class="pri" data-cm="save">Save As\u2026</b></div></div>'''
    return card("compare", "Preview &amp; compare", "A before and after sheet shows the original and the edited page with the changed area outlined. Everything is saved with Save As\u2026 into a new file; the original PDF is never changed.", ui)

def c_callas():
    def li(sel, ico, name, sub, key):
        return f'<div class="cli{" on" if sel else ""}" data-cl="{key}">{ic(ico)}<div><b>{name}</b><small>{sub}</small></div>{ic("check","ic ck") if sel else ""}</div>'
    ui = f'''<div class="cal-pages">{page("rgb", "", "cal-a")}{page("rgb", '<i class="fixed"></i>', "cal-b")}</div>
<div class="panel">{tabs("Callas")}<div class="ptitle">Callas</div>
<div class="grp"><div class="runrow"><b class="runbtn" data-cl="run">{ic("play")}Run</b><small data-cl="runname">PPP_Digitalprintingcolor</small></div>
<div class="cbar"><i></i></div>
<div class="cres"><div class="tiles"><div class="tile e"><b>0</b><small>Errors</small></div><div class="tile w"><b>1</b><small>Warnings</small></div><div class="tile i"><b>0</b><small>Info</small></div></div><div class="tile fx"><b>12</b><small>Fixes applied</small></div></div>
<small class="dim" data-cl="note">The original is never changed. Results are written beside it (or in the output folder).</small></div>
<div class="grp">{gh("folder","Profile library")}
<div class="btns2"><b>Open\u2026</b><b>Scan folder\u2026</b></div>
<div class="seg two sm"><b class="on">Type</b><b>Folder</b><b>My groups</b></div>
<div class="lh">{ic("dn")}Profiles <em>2</em></div>{li(True,"check","PPP_Digitalprintingcolor","PPP_Digitalprintingcolor","a")}{li(False,"check","Sample Check","Synthetic profile for Loupe tests","b")}
<div class="lh">{ic("dn")}Fixups <em>2</em></div>{li(False,"fix","Remove Prepress Note","Duplo 648 Tagger.kfpx","c")}{li(False,"fix","Sample Fixup","Synthetic fixup package for Loupe tests","d")}
<div class="lh">{ic("dn")}Process plans <em>1</em></div>{li(False,"swap","Sample Process Plan","Synthetic process plan for Loupe tests","e")}</div></div>
'''
    return card("callas", "callas pdfToolbox", "Run your pdfToolbox profiles, fixups and process plans from the Callas tab. The original is never changed; results are written beside it.", ui)

def demos_section():
    cards = [c_toolbar(), c_seps(), c_ink(), c_boxes(), c_fonts(), c_preflight(), c_reports(), c_arrange(), c_find(), c_recolour(), c_compare(), c_callas()]
    return f'''<section class="section" id="demos">
{SPRITE}
<div class="wrap">
<div class="section-head reveal"><h2>Everything a print check needs</h2>
<p>Each panel is Loupe&rsquo;s real interface rebuilt in code, not a screenshot. Values shown are examples.</p></div>
<div class="demos">
{"".join(cards)}
</div>
<p class="note reveal"><strong>You need your own pdfToolbox.</strong> callas pdfToolbox is a separate commercial product from callas software. It is not included with Loupe. Loupe finds an installed pdfToolbox command-line tool and needs a valid pdfToolbox licence to run profiles, fixups and process plans. Everything else in Loupe works without it.</p>
</div>
</section>'''
