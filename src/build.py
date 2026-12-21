"""Builds the site into _site/: index.html (Bangla), en/index.html (English)
and the /admin editor.

Text comes from src/content.py; products and categories from
data/catalogue.json (edited by the owner at /admin). Also crops product photos
to 3:4 WebP files and trims the heading font to only the letters used.
Run from the repo root:
    python3 src/build.py
Needs: Pillow (with WebP), fonttools (pyftsubset) and brotli. GitHub Actions
runs this on every push to main and publishes _site/ to GitHub Pages.
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import quote

from PIL import Image, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
OUT = os.path.join(ROOT, "_site")
sys.path.insert(0, SRC)
import content as C  # noqa: E402

with open(os.path.join(ROOT, "data", "catalogue.json"), encoding="utf-8") as f:
    CATALOGUE = json.load(f)
CATEGORIES = CATALOGUE["categories"]
PRODUCTS = CATALOGUE["products"]

BN_DIGITS = str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯")
WA_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm5.3 14.2c-.2.6-1.3 1.2-1.8 1.2-.5.1-1 .2-3.3-.7-2.8-1.1-4.5-3.9-4.7-4.1-.1-.2-1.1-1.5-1.1-2.9s.7-2 1-2.3c.2-.3.5-.3.7-.3h.5c.2 0 .4 0 .6.5l.8 2c.1.2.1.4 0 .5l-.4.6-.4.4c-.1.2-.3.3-.1.6.2.3.8 1.3 1.7 2.1 1.2 1 2.1 1.3 2.4 1.5.3.1.5.1.6-.1l.9-1.1c.2-.3.4-.2.6-.1l1.9.9c.3.1.5.2.5.3.1.2.1.7-.2 1.4z"/></svg>'
PHONE_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8a15 15 0 0 0 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.1.4 2.3.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1A17 17 0 0 1 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.3.2 2.5.6 3.6.1.3 0 .7-.2 1z"/></svg>'
CORNER = '<svg class="c {cls}" viewBox="0 0 44 44" aria-hidden="true"><path d="M1 43V14C1 6 6 1 14 1h29"/><path d="M7 43V18c0-6 5-11 11-11h25" opacity=".55"/><path d="M14 14c4-6 12-5 12 1 0 4-5 5-7 2"/><circle cx="14" cy="14" r="1.6"/></svg>'
ORN = '<svg class="orn" viewBox="0 0 120 14" aria-hidden="true"><path d="M0 7h44M76 7h44"/><path d="M60 1l6 6-6 6-6-6z"/><circle cx="48" cy="7" r="1.5"/><circle cx="72" cy="7" r="1.5"/></svg>'

e = html.escape

# (width, WebP quality). Small sizes stay light for cheap phones; the largest
# sizes, which only sharp screens download, are near full quality.
HERO_PHONE = ((360, 64), (540, 68), (720, 74), (951, 86))
HERO_WIDE = ((720, 76), (1080, 82), (1440, 86))


def wa_link(text):
    return f"https://wa.me/{C.PHONE_INTL}?text={quote(text)}"


def fmt_price(n, lang):
    """8180 -> 8,180 and 125000 -> 1,25,000 (Bangladeshi grouping)."""
    s = str(int(n))
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        s = ",".join(([head] if head else []) + groups + [tail])
    return s.translate(BN_DIGITS) if lang == "bn" else s


def name_of(p, lang):
    """English page falls back to the Bangla name if no English one was given."""
    return (p.get("en") or p["bn"]) if lang == "en" else p["bn"]


# ---------- images ----------
def bake_fade(im):
    """Paint the maroon fade (which the text sits on) into the photo itself.
    That area is covered by the CSS gradient anyway, and flat colour costs
    almost nothing to download, so the hero can be sharp and still small."""
    W, H = im.size
    mask = Image.new("L", (1, H))
    for y in range(H):
        f = y / H
        a = 0 if f < .5 else (1 if f > .86 else (f - .5) / .36)
        mask.putpixel((0, y), int(255 * a ** 1.3))
    return Image.composite(Image.new("RGB", (W, H), (58, 8, 17)), im, mask.resize((W, H)))


def make_images():
    os.makedirs(os.path.join(OUT, "img", "p"), exist_ok=True)
    for p in PRODUCTS:
        # exif_transpose: phone photos are often stored sideways with a rotate flag
        im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, "photos", p["photo"]))).convert("RGB")
        w, h = im.size
        l, t, r, b = p.get("crop") or (0, 0, 1, 1)
        box = [w * l, h * t, w * r, h * b]
        bw, bh = box[2] - box[0], box[3] - box[1]
        # trim to exactly 3:4 around the centre of the box
        if bw / bh > 3 / 4:
            nw = bh * 3 / 4
            box[0] += (bw - nw) / 2
            box[2] = box[0] + nw
        else:
            nh = bw * 4 / 3
            box[1] += (bh - nh) / 2
            box[3] = box[1] + nh
        c = im.crop(tuple(int(v) for v in box))
        # small file for cheap phones; a sharp one for good screens (never
        # larger than the source, so nothing is upscaled)
        c.resize((330, 440), Image.Resampling.LANCZOS).save(
            os.path.join(OUT, "img", "p", f"{p['id']}.webp"), "WEBP", quality=50, method=6)
        W2 = min(660, c.size[0] // 2 * 2)
        c.resize((W2, W2 * 4 // 3), Image.Resampling.LANCZOS).save(
            os.path.join(OUT, "img", "p", f"{p['id']}-hd.webp"), "WEBP", quality=80, method=6)
        p["hd_w"] = W2
    im = Image.open(os.path.join(SRC, "photos", "122137347339281732_og.jpg")).convert("RGB")
    w, h = im.size
    # Phones: a tall crop that matches a phone screen, so it is not zoomed in.
    # Each phone downloads only the size its screen needs; 951 is the most
    # the original photo has, so good phones get that at high quality.
    tall = im.crop((int(w * .17), 0, int(w * .83), h))
    for W, q in HERO_PHONE:
        im_w = tall.resize((W, round(W * tall.size[1] / tall.size[0])), Image.Resampling.LANCZOS)
        bake_fade(im_w).save(os.path.join(OUT, "img", f"hero-{W}.webp"), "WEBP", quality=q, method=6)
    # Laptops/desktops: the whole photo, shown beside the text, high quality.
    for W, q in HERO_WIDE:
        im.resize((W, W * h // w), Image.Resampling.LANCZOS).save(
            os.path.join(OUT, "img", f"hero-wide-{W}.webp"), "WEBP", quality=q, method=6)
    shop = Image.open(os.path.join(SRC, "photos", "profile.jpg")).convert("RGB")
    shop.resize((480, 480), Image.Resampling.LANCZOS).save(
        os.path.join(OUT, "img", "showroom.webp"), "WEBP", quality=55, method=6)
    shop.save(os.path.join(OUT, "img", "showroom-hd.webp"), "WEBP", quality=80, method=6)
    # share image for Facebook/WhatsApp link previews
    og = im.crop((0, int(h * .1), w, int(h * .1) + int(w / 1.91)))
    og.resize((1200, 628), Image.Resampling.LANCZOS).save(os.path.join(OUT, "img", "share.jpg"), "JPEG", quality=72)


# ---------- page ----------
CSS = """
@font-face{font-family:Tiro;src:url(%FONT%) format("woff2");font-display:swap}
*{box-sizing:border-box;margin:0;padding:0}
html{scroll-behavior:smooth}
body{font-family:"Noto Sans Bengali","Kohinoor Bangla","Bangla Sangam MN","Shonar Bangla",Vrinda,system-ui,sans-serif;background:#3a0811;color:#f3dfb2;line-height:1.55;-webkit-text-size-adjust:100%}
a{color:inherit;text-decoration:none}
img{max-width:100%;display:block}
.t{font-family:Tiro,"Noto Serif Bengali",Georgia,serif;font-weight:400}
svg.c,svg.orn{fill:none;stroke:#d4a64a;stroke-width:1.2}
svg.c circle,svg.orn circle{fill:#d4a64a}
.wrap{max-width:560px;margin:0 auto}
/* hero */
.hero{position:relative;height:100vh;height:100svh;min-height:600px;max-height:900px;overflow:hidden;background:#4a0b16;display:flex;flex-direction:column;justify-content:flex-end}
.hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:50% 15%}
.shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(58,8,17,.25) 0%,rgba(58,8,17,0) 18%,rgba(58,8,17,0) 45%,rgba(58,8,17,.8) 66%,#3a0811 84%)}
.frame{position:absolute;inset:12px;border:1px solid rgba(212,166,74,.55);pointer-events:none}
.c{position:absolute;width:44px;height:44px}
.c.tl{top:-1px;left:-1px}.c.tr{top:-1px;right:-1px;transform:scaleX(-1)}.c.bl{bottom:-1px;left:-1px;transform:scaleY(-1)}.c.br{bottom:-1px;right:-1px;transform:scale(-1,-1)}
.lang{position:absolute;top:26px;right:28px;font:400 13px/1 system-ui,sans-serif;letter-spacing:.04em;color:#e8c06a;padding:8px 4px;border-bottom:1px solid rgba(212,166,74,.7)}
.copy{position:relative;padding:0 32px 42px;text-align:center}
.copy h1{font-size:46px;line-height:1.1;color:#e8c06a}
.alt{margin-top:2px;font-family:Tiro,Georgia,serif;font-size:15px;color:#d4a64a}
.alt:lang(en){letter-spacing:.1em}
.tag{margin-top:14px;font-size:18px}
.cats{margin-top:6px;font-size:13px;color:#d9b9a0}
.btn{display:flex;align-items:center;justify-content:center;gap:10px;border:1px solid #d4a64a;color:#e8c06a;font-size:16px;padding:13px;background:rgba(58,8,17,.45)}
.btn svg{width:19px;height:19px;fill:currentColor;flex:none}
.copy .btn{margin-top:22px}
.down{display:inline-block;margin-top:14px;font-size:13px;color:#d9b9a0;padding:4px}
/* sections */
section{padding:52px 16px 8px}
.head{text-align:center;margin-bottom:22px}
.orn{width:120px;height:14px;display:block;margin:0 auto 12px}
.head h2{font-size:30px;line-height:1.2;color:#e8c06a}
.head p{margin:10px auto 0;font-size:14px;color:#d9b9a0;max-width:420px}
.jump{display:flex;flex-wrap:wrap;justify-content:center;gap:6px 18px;margin:0 0 6px;font-size:14px}
.jump a{color:#f3dfb2;border-bottom:1px solid rgba(212,166,74,.6);padding:4px 0}
.jump span{color:#d4a64a;font-size:12px;margin-left:3px}
.cat{padding-top:34px}
.cat h3{display:flex;align-items:center;gap:12px;font-size:22px;color:#e8c06a;margin-bottom:14px}
.cat h3:after{content:"";flex:1;height:1px;background:rgba(212,166,74,.45)}
.grid{display:flex;flex-wrap:wrap;margin:0 -6px}
.p{width:50%;padding:0 6px 22px;display:flex;flex-direction:column}
.pf{margin-top:auto}
.ph{position:relative;border:1px solid rgba(212,166,74,.55);padding:3px}
.ph img{width:100%;height:auto;aspect-ratio:3/4;background:#4a0b16}
.off{position:absolute;right:3px;top:3px;background:#d4a64a;color:#3a0811;font-size:11px;padding:2px 7px}
.sold{position:absolute;left:3px;right:3px;bottom:3px;background:rgba(58,8,17,.9);color:#f3dfb2;font-size:12px;padding:5px;text-align:center;border-top:1px solid #d4a64a}
.p.is-sold img{opacity:.55}
.p h4{margin-top:10px;font-size:16px;line-height:1.35;color:#f3dfb2}
.p .ds{margin-top:4px;font-size:12px;color:#d9b9a0;line-height:1.45}
.pr{margin-top:6px;font-size:12px;line-height:20px;color:#d4a64a}
.pr b{font-weight:500;font-size:14px;color:#e8c06a}
.p .btn{margin-top:10px;font-size:14px;padding:9px 6px;gap:7px}
.p .btn svg{width:16px;height:16px}
.fb{display:block;margin-top:6px;text-align:center;font-size:12px;color:#d9b9a0;padding:4px}
/* how */
.steps{list-style:none;max-width:420px;margin:0 auto;position:relative}
.steps li{position:relative;padding:0 0 22px 46px;font-size:15px}
.steps li:before{content:"";position:absolute;left:0;top:-2px;width:30px;height:30px;border:1px solid #d4a64a;transform:rotate(45deg);}
.steps li span{position:absolute;left:0;top:-2px;width:30px;height:30px;line-height:30px;text-align:center;color:#e8c06a;font-family:Tiro,Georgia,serif;font-size:15px}
.steps li:not(:last-child):after{content:"";position:absolute;left:15px;top:36px;bottom:4px;width:1px;background:rgba(212,166,74,.4)}
.note{max-width:420px;margin:4px auto 0;border:1px solid rgba(212,166,74,.45);padding:10px 14px;font-size:14px;color:#e8c06a;text-align:center}
/* visit */
.visit{max-width:420px;margin:0 auto;text-align:center}
.visit .ph{max-width:300px;margin:0 auto}
.visit .ph img{aspect-ratio:1/1}
.quote{margin-top:18px;font-size:19px;color:#f3dfb2}
.addr{margin-top:14px;font-size:15px;color:#d9b9a0}
.row{display:flex;gap:10px;margin-top:18px}
.row .btn{flex:1;font-size:15px;padding:12px 8px}
/* footer */
footer{margin-top:56px;padding:34px 16px 96px;border-top:1px solid rgba(212,166,74,.35);text-align:center;font-size:13px;color:#d9b9a0}
footer .t{font-size:24px;color:#e8c06a}
footer p{margin-top:6px}
footer a{border-bottom:1px solid rgba(212,166,74,.5)}
/* sticky bar */
.bar{position:fixed;left:0;right:0;bottom:0;display:flex;background:#3a0811;border-top:1px solid #d4a64a;transform:translateY(110%);transition:transform .25s}
.bar.on{transform:none}
.bar a{flex:1;display:flex;align-items:center;justify-content:center;gap:8px;padding:13px;font-size:15px;color:#e8c06a}
.bar a+a{border-left:1px solid rgba(212,166,74,.5)}
.bar svg{width:18px;height:18px;fill:currentColor}
@media (min-width:700px){.p{width:33.33%}.hero{max-height:none}}
/* laptops: photo on the left at a size the original can fill sharply, text on the right */
@media (min-width:900px){
.hero{flex-direction:row;align-items:center;min-height:620px}
.hero img{right:auto;width:52%;object-position:50% 30%}
.shade{background:linear-gradient(90deg,rgba(58,8,17,0) 40%,rgba(58,8,17,.7) 49%,#3a0811 52%)}
.copy{margin-left:52%;width:48%;padding:0 5vw}
.copy h1{font-size:64px}.tag{font-size:22px}.cats{font-size:15px}
.copy .btn{max-width:380px;margin:28px auto 0}
.wrap{max-width:1000px}.p{width:25%}
.bar{display:none}
}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}.bar{transition:none}}
"""

JS = "(function(){var b=document.getElementById('bar'),h=document.getElementById('top');if(!b||!h||!window.addEventListener)return;function f(){var s=window.pageYOffset||document.documentElement.scrollTop;b.className=s>h.offsetHeight*.7?'bar on':'bar'}window.addEventListener('scroll',f,{passive:true});f()})();"


def minify_css(s):
    s = re.sub(r"/\*.*?\*/", "", s, flags=re.S)
    s = re.sub(r"\s*\n\s*", "", s)
    return s


def product_card(p, s, lang, prefix):
    name = name_of(p, lang)
    desc = p.get("desc_" + lang)
    price, sold, offer = p.get("price"), p.get("sold"), p.get("offer") and p.get("price")
    if sold:
        msg = s["wa_similar"].format(name=name)
        price_line = f'<p class="pr">{e(s["sold_note"])}</p>'
        button = s["ask_similar"]
    else:
        msg = s["wa_msg"].format(name=name)
        if price:
            label = s["offer"] if offer else s["price"]
            price_line = f'<p class="pr">{e(label)}<b>{fmt_price(price, lang)}</b></p>'
        else:
            price_line = f'<p class="pr">{e(s["ask_price"])}</p>'
        button = s["card_order"]
    badges = (f'<span class="off">{e(s["offer_badge"])}</span>' if offer and not sold else "") + \
             (f'<span class="sold">{e(s["sold_badge"])}</span>' if sold else "")
    fb = (f'<a class="fb" href="{C.FB_POST.format(p["post"])}" rel="noopener">{e(s["see_fb"])}</a>'
          if p.get("post") else "")
    lang_attr = ' lang="bn"' if lang == "en" and not p.get("en") else ""
    return (
        f'<article class="p{" is-sold" if sold else ""}"><div class="ph"><img src="{prefix}img/p/{p["id"]}.webp" '
        f'srcset="{prefix}img/p/{p["id"]}.webp 330w,{prefix}img/p/{p["id"]}-hd.webp {p["hd_w"]}w" '
        f'sizes="(min-width:900px) 240px,(min-width:700px) 180px,50vw" width="330" height="440" '
        f'loading="lazy" decoding="async" alt="{e(name)}">{badges}</div>'
        f'<h4 class="t"{lang_attr}>{e(name)}</h4>'
        + (f'<p class="ds">{e(desc)}</p>' if desc else "")
        # price, order and Facebook sit at the bottom so they line up across a row
        + '<div class="pf">' + price_line
        + f'<a class="btn" href="{e(wa_link(msg))}">{WA_ICON}{e(button)}</a>' + fb + '</div></article>'
    )


def page(lang):
    s = C.T[lang]
    prefix = "" if lang == "bn" else "../"
    font = prefix + "fonts/tiro.woff2"
    general = e(wa_link(s["wa_general"]))
    tel = f"tel:+{C.PHONE_INTL}"
    phone_set = ",".join(f"{prefix}img/hero-{W}.webp {W}w" for W, _ in HERO_PHONE)
    wide_set = ",".join(f"{prefix}img/hero-wide-{W}.webp {W}w" for W, _ in HERO_WIDE)
    # on laptops the photo fills the screen height at 3:4, so its width is 75vh
    wide_sizes = "max(52vw,75vh)"
    corners = "".join(CORNER.format(cls=c) for c in ("tl", "tr", "bl", "br"))

    # newest first; sold pieces go to the end of their category
    def newest_first(items):
        return sorted(items, key=lambda p: p.get("added", ""), reverse=True)
    by_cat = {}
    for c in CATEGORIES:
        items = [p for p in PRODUCTS if p["cat"] == c["id"]]
        by_cat[c["id"]] = (newest_first([p for p in items if not p.get("sold")])
                           + newest_first([p for p in items if p.get("sold")]))

    def cat_name(c):
        return (c.get("en") or c["bn"]) if lang == "en" else c["bn"]

    def count(n):
        return str(n).translate(BN_DIGITS) if lang == "bn" else n
    jump = "".join(
        f'<a href="#{c["id"]}">{e(cat_name(c))}<span>{count(len(by_cat[c["id"]]))}</span></a>'
        for c in CATEGORIES if by_cat[c["id"]])
    cats = "".join(
        f'<div class="cat" id="{c["id"]}"><h3 class="t">{e(cat_name(c))}</h3><div class="grid">'
        + "".join(product_card(p, s, lang, prefix) for p in by_cat[c["id"]]) + "</div></div>"
        for c in CATEGORIES if by_cat[c["id"]])
    steps = "".join(f'<li><span>{str(i + 1).translate(BN_DIGITS) if lang == "bn" else i + 1}</span>{e(t)}</li>'
                    for i, t in enumerate(s["steps"]))

    url = C.SITE_URL + ("" if lang == "bn" else "en/")
    ld = {
        "@context": "https://schema.org", "@type": "ClothingStore",
        "name": "Swapnil Fashion", "alternateName": "স্বপ্নীল ফ্যাশন", "url": C.SITE_URL,
        "telephone": "+" + C.PHONE_INTL, "image": C.SITE_URL + "img/share.jpg",
        "address": {"@type": "PostalAddress", "streetAddress": "Azir Market, Lane 1",
                    "addressLocality": "Beanibazar", "addressRegion": "Sylhet", "addressCountry": "BD"},
        "areaServed": "Sylhet", "sameAs": [C.FACEBOOK_PAGE],
    }

    return f"""<!doctype html>
<html lang="{s['lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(s['title'])}</title>
<meta name="description" content="{e(s['meta'])}">
<meta name="theme-color" content="#3a0811">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="bn" href="{C.SITE_URL}">
<link rel="alternate" hreflang="en" href="{C.SITE_URL}en/">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(s['name'])} — {e(s['tag'])}">
<meta property="og:description" content="{e(s['meta'])}">
<meta property="og:image" content="{C.SITE_URL}img/share.jpg">
<meta property="og:url" content="{url}">
<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">
<link rel="preload" as="image" media="(max-width:899px)" imagesrcset="{phone_set}" imagesizes="100vw" fetchpriority="high">
<link rel="preload" as="image" media="(min-width:900px)" imagesrcset="{wide_set}" imagesizes="{wide_sizes}" fetchpriority="high">
<link rel="preload" href="{font}" as="font" type="font/woff2" crossorigin>
<style>{minify_css(CSS).replace('%FONT%', font)}</style>
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<header class="hero" id="top">
<picture><source media="(min-width:900px)" srcset="{wide_set}" sizes="{wide_sizes}"><img src="{prefix}img/hero-360.webp" srcset="{phone_set}" sizes="100vw" width="360" height="727" fetchpriority="high" alt="{e(s['hero_alt'])}"></picture>
<div class="shade"></div>
<div class="frame">{corners}</div>
<a class="lang" href="{s['other_href']}" hreflang="{'en' if lang == 'bn' else 'bn'}">{e(s['other_lang'])}</a>
<div class="copy">
<h1 class="t">{e(s['name'])}</h1>
<p class="alt" lang="{'en' if lang == 'bn' else 'bn'}">{e(s['name_alt'])}</p>
<p class="tag t">{e(s['tag'])}</p>
<p class="cats">{e(s['cats'])}</p>
<a class="btn" href="{general}">{WA_ICON}{e(s['order'])}</a>
<a class="down" href="#new">{e(s['see_new'])} ⌄</a>
</div>
</header>
<main class="wrap">
<section id="new">
<div class="head">{ORN}<h2 class="t">{e(s['new_title'])}</h2><p>{e(s['new_intro'])}</p></div>
<nav class="jump">{jump}</nav>
{cats}
</section>
<section id="how">
<div class="head">{ORN}<h2 class="t">{e(s['how_title'])}</h2></div>
<ol class="steps">{steps}</ol>
<p class="note">{e(s['delivery'])}</p>
</section>
<section id="visit">
<div class="head">{ORN}<h2 class="t">{e(s['visit_title'])}</h2></div>
<div class="visit">
<div class="ph"><img src="{prefix}img/showroom.webp" srcset="{prefix}img/showroom.webp 480w,{prefix}img/showroom-hd.webp 720w" sizes="300px" width="480" height="480" loading="lazy" decoding="async" alt="{e(s['shop_alt'])}"></div>
<p class="quote t">{e(s['visit_text'])}</p>
<p class="addr">{e(s['addr'][0])}<br>{e(s['addr'][1])}</p>
<div class="row"><a class="btn" href="{C.MAPS_URL}" rel="noopener">{e(s['map'])}</a><a class="btn" href="{tel}">{PHONE_ICON}{e(s['call'])}</a></div>
</div>
</section>
</main>
<footer>
<p class="t">{e(s['name'])}</p>
<p>{e(s['promise'])}</p>
<p>{e(s['addr'][0])}, {e(s['addr'][1])} · <a href="{tel}">{e(s['phone_disp'])}</a></p>
<p><a href="{C.FACEBOOK_PAGE}" rel="noopener">{e(s['fb'])}</a></p>
<p>{e(s['copy'])}</p>
</footer>
<nav class="bar" id="bar"><a href="{general}">{WA_ICON}{e(s['bar_wa'])}</a><a href="{tel}">{PHONE_ICON}{e(s['bar_call'])}</a></nav>
<script>{JS}</script>
</body>
</html>
"""


# ---------- font ----------
def font_text(pages):
    text = ""
    for h in pages:
        for m in re.finditer(r'<(\w+)[^>]*class="[^"]*\bt\b[^"]*"[^>]*>(.*?)</\1>', h, re.S):
            text += re.sub("<[^>]+>", "", html.unescape(m.group(2)))
        for m in re.finditer(r'class="(?:alt|steps)"[^>]*>(.*?)</', h, re.S):
            text += html.unescape(m.group(1))
    # digits for step numbers + full basic Latin for the English page, and the
    # vowel-sign parts the shaper splits ো/ৌ into
    text += "০১২৩৪৫৬৭৮৯0123456789" + "".join(chr(c) for c in range(0x20, 0x7F)) + "ৌা্"
    return "".join(sorted(set(text)))


def make_font(pages):
    txt = os.path.join(tempfile.mkdtemp(), "font-glyphs.txt")
    open(txt, "w", encoding="utf-8").write(font_text(pages))
    # Tiro Bangla's own shaping features. Leaving out dist/calt/rclt drops the
    # space after ং (e.g. "ম্যাচিং শাড়ি" renders as one word).
    feats = "abvs,akhn,blwf,blws,calt,ccmp,cjct,half,init,liga,nukt,pres,pstf,psts,rclt,rphf,vatu,abvm,blwm,dist,kern"
    subprocess.run(["pyftsubset", os.path.join(SRC, "TiroBangla-Regular.ttf"), f"--text-file={txt}",
                    f"--layout-features={feats}", "--no-hinting", "--desubroutinize", "--flavor=woff2",
                    "--output-file=" + os.path.join(OUT, "fonts", "tiro.woff2")], check=True)


def main():
    # start clean so photos of deleted products don't linger
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(os.path.join(OUT, "en"))
    os.makedirs(os.path.join(OUT, "fonts"))
    make_images()
    pages = {"bn": page("bn"), "en": page("en")}
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(pages["bn"])
    open(os.path.join(OUT, "en", "index.html"), "w", encoding="utf-8").write(pages["en"])
    make_font(pages.values())
    open(os.path.join(OUT, "favicon.svg"), "w").write(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" fill="#3a0811"/>'
        '<rect x="4" y="4" width="56" height="56" fill="none" stroke="#d4a64a" stroke-width="2"/>'
        '<path d="M32 14l14 18-14 18-14-18z" fill="none" stroke="#e8c06a" stroke-width="3"/></svg>')
    # the owner's editor; ADMIN_API can be overridden for local testing
    os.makedirs(os.path.join(OUT, "admin"))
    api = os.environ.get("ADMIN_API", C.ADMIN_API)
    with open(os.path.join(ROOT, "admin", "index.html"), encoding="utf-8") as f:
        admin = f.read().replace("%API%", api).replace("%SITE%", C.SITE_URL)
    open(os.path.join(OUT, "admin", "index.html"), "w", encoding="utf-8").write(admin)
    open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nDisallow: /admin/\n")
    host = C.SITE_URL.split("//")[1].strip("/")
    open(os.path.join(OUT, "CNAME"), "w").write(host + "\n")
    print(f"built {len(PRODUCTS)} products into _site/")


if __name__ == "__main__":
    main()
