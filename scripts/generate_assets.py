#!/usr/bin/env python3
"""Generate every SVG panel for Shivansh's GitHub profile README.

Design: dark navy/indigo gradient panels, lime accent, mono section labels
(~/about, ~/featured-work, ...), bold sans headlines, starfield + glow.
Animations are SMIL so they run when GitHub serves the SVG as an <img>.

Usage:
    python scripts/generate_assets.py            # static panels + dynamic from snapshot
    python scripts/update_profile.py             # fetch fresh data, then regenerate
"""
import json
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")

# ---------- palette ----------
BG1, BG2 = "#070b26", "#0b1038"
INDIGO, VIOLET, TEAL = "#4c3fd8", "#7b5cff", "#0e7c86"
LIME, LIME2 = "#c8f542", "#a8e02e"
INK, MUTED, FAINT = "#f4f6ff", "#a7add6", "#6f76a8"
BORDER = "rgba(140,150,255,0.28)"
SANS = "'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
W = 1200


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def stars(w, h, seed=7, n=90):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        x, y = rng.uniform(6, w - 6), rng.uniform(6, h - 6)
        r = rng.choice([1, 1, 1.4, 1.8])
        o = rng.uniform(0.12, 0.55)
        # Gentle life: slow drift a few px and a soft twinkle, each star on
        # its own clock (negative begin = already mid-cycle at load).
        dx, dy = rng.uniform(-4, 4), rng.uniform(-3, 3)
        drift = rng.uniform(6, 11)
        twinkle = rng.uniform(2.6, 5.2)
        begin = -rng.uniform(0, 6)
        out.append(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#cfd6ff" opacity="{o:.2f}">'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;{dx:.1f} {dy:.1f};0 0" dur="{drift:.1f}s" '
            f'begin="{begin:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" '
            f'values="{o:.2f};{o * 0.35:.2f};{o:.2f}" dur="{twinkle:.1f}s" '
            f'begin="{begin:.1f}s" repeatCount="indefinite"/></circle>')
    return "".join(out)


def panel_open(w, h, gid, glow="tl"):
    """Gradient bg + radial glows + starfield + rounded border, clipped."""
    glows = {
        "tl": [(180, -60, 420, VIOLET, 0.55), (w - 120, h * 0.55, 380, TEAL, 0.45),
               (w * 0.45, h + 90, 360, LIME2, 0.30)],
        "tr": [(w - 160, -70, 440, VIOLET, 0.55), (90, h * 0.8, 340, TEAL, 0.40),
               (w * 0.55, h + 100, 340, LIME2, 0.26)],
        "flat": [(w * 0.5, -160, 520, INDIGO, 0.45), (w - 60, h + 60, 300, TEAL, 0.30)],
    }[glow]
    defs = [f'<linearGradient id="{gid}bg" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0" stop-color="{BG2}"/><stop offset="1" stop-color="{BG1}"/>'
            f'</linearGradient>',
            f'<clipPath id="{gid}clip"><rect width="{w}" height="{h}" rx="18"/></clipPath>']
    body = [f'<rect width="{w}" height="{h}" rx="18" fill="url(#{gid}bg)"/>']
    for i, (cx, cy, r, col, op) in enumerate(glows):
        defs.append(f'<radialGradient id="{gid}g{i}"><stop offset="0" stop-color="{col}" '
                    f'stop-opacity="{op}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/>'
                    f'</radialGradient>')
        body.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#{gid}g{i})"/>')
    body.append(stars(w, h, seed=sum(gid.encode()) % 999))
    # Soft entrance for every panel: content fades in while rising gently.
    # SMIL spline = ease-out; fill="freeze" holds the resting state.
    ease = ('calcMode="spline" keyTimes="0;1" keySplines="0.22 0.61 0.21 1" '
            'fill="freeze"')
    enter = (f'<g>'
             f'<animate attributeName="opacity" values="0;1" dur="0.9s" {ease}/>'
             f'<animateTransform attributeName="transform" type="translate" '
             f'values="0 16;0 0" dur="0.9s" {ease}/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img">'
            f'<defs>{"".join(defs)}</defs>'
            f'<g clip-path="url(#{gid}clip)">{"".join(body)}{enter}')


def panel_close(w, h):
    return (f'</g></g><rect width="{w}" height="{h}" rx="18" fill="none" '
            f'stroke="{BORDER}" stroke-width="1.5"/></svg>')


def write(name, svg):
    # -v5 suffix: GitHub's image cache ignores ?v= query strings, so a new
    # filename is the only reliable way to make profile changes show at once.
    name = name.replace(".svg", "-v5.svg")
    path = os.path.join(ASSETS, name)
    with open(path, "w") as f:
        f.write(svg)
    print("wrote", name, len(svg))


# ---------- hero ----------
def hero():
    w, h = W, 400
    s = panel_open(w, h, "hero", "tl")
    # orbit rings, right side
    cx, cy = 1046, 148
    for r, op in [(62, 0.5), (104, 0.32), (150, 0.2)]:
        s += (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" '
              f'stroke="rgba(170,180,255,{op})" stroke-width="1.2" stroke-dasharray="3 6"/>')
    # orbiting dots
    for r, dur, col, rad in [(104, 14, LIME, 6), (150, 22, "#57c8ff", 5), (62, 9, VIOLET, 4)]:
        s += (f'<circle r="{rad}" fill="{col}"><animateMotion dur="{dur}s" '
              f'repeatCount="indefinite" path="M {cx - r} {cy} a {r} {r} 0 1 1 {2 * r} 0 '
              f'a {r} {r} 0 1 1 {-2 * r} 0"/></circle>')
    s += (f'<circle cx="{cx}" cy="{cy}" r="34" fill="{LIME}">'
          f'<animate attributeName="r" values="34;37;34" dur="3s" repeatCount="indefinite"/></circle>'
          f'<text x="{cx}" y="{cy + 8}" text-anchor="middle" font-family="{MONO}" '
          f'font-size="24" font-weight="700" fill="#10163a">&lt;/&gt;</text>')
    # terminal line + blinking cursor
    s += (f'<text x="64" y="86" font-family="{MONO}" font-size="25" fill="{MUTED}">~ '
          f'<tspan fill="{LIME}" font-weight="700">$</tspan> '
          f'<tspan fill="{INK}" font-weight="700">whoami</tspan></text>'
          f'<rect x="212" y="64" width="13" height="27" fill="{MUTED}">'
          f'<animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>')
    # name
    s += (f'<text x="62" y="182" font-family="{SANS}" font-size="70" font-weight="800" '
          f'fill="{INK}" letter-spacing="-1">Shivansh Singh '
          f'<tspan fill="{LIME}">Pokhariya</tspan></text>')
    # tagline with lime slashes
    # textLength locks the tagline end so the logo sits right after the
    # slash in every font the viewer's system substitutes.
    s += (f'<text x="64" y="238" font-family="{SANS}" font-size="30" fill="{INK}" '
          f'textLength="385" lengthAdjust="spacingAndGlyphs">'
          f'physics <tspan fill="{LIME}" font-weight="700">/</tspan> '
          f'artificial intelligence</text>')
    # NVIDIA eyemark only (no wordmark), one space after the tagline.
    s += ('<g transform="translate(461 198) scale(2.2)"><path fill="#76b900" d="'
          'M8.948 8.798v-1.43a6.7 6.7 0 0 1 .424-.018c3.922-.124 6.493 3.374 '
          '6.493 3.374s-2.774 3.851-5.75 3.851c-.398 0-.787-.062-1.158-.185'
          'v-4.346c1.528.185 1.837.857 2.747 2.385l2.04-1.714s-1.492-1.952-4-1.952'
          'a6.016 6.016 0 0 0-.796.035m0-4.735v2.138l.424-.027c5.45-.185 9.01 '
          '4.47 9.01 4.47s-4.08 4.964-8.33 4.964c-.37 0-.733-.035-1.095-.097'
          'v1.325c.3.035.61.062.91.062 3.957 0 6.82-2.023 9.593-4.408.459.371 '
          '2.34 1.263 2.73 1.652-2.633 2.208-8.772 3.984-12.253 3.984-.335 0'
          '-.653-.018-.971-.053v1.864H24V4.063zm0 10.326v1.131c-3.657-.654-4.673'
          '-4.46-4.673-4.46s1.758-1.944 4.673-2.262v1.237H8.94c-1.528-.186-2.73 '
          '1.245-2.73 1.245s.68 2.412 2.739 3.11M2.456 10.9s2.164-3.197 6.5-3.533'
          'V6.201C4.153 6.59 0 10.653 0 10.653s2.35 6.802 8.948 7.42v-1.237'
          'c-4.84-.6-6.492-5.936-6.492-5.936z"/></g>')
    # pills
    s += (f'<rect x="64" y="278" width="292" height="48" rx="24" fill="{LIME}"/>'
          f'<text x="210" y="310" text-anchor="middle" font-family="{SANS}" font-size="23" '
          f'font-weight="700" fill="#10163a">@shivvpokhariya-lgtm</text>'
          f'<rect x="376" y="278" width="262" height="48" rx="24" fill="rgba(10,14,46,0.55)" '
          f'stroke="rgba(170,180,255,0.45)" stroke-width="1.4"/>'
          f'<circle cx="406" cy="302" r="7" fill="#3ddc84">'
          f'<animate attributeName="opacity" values="1;0.35;1" dur="2s" repeatCount="indefinite"/></circle>'
          f'<text x="426" y="310" font-family="{SANS}" font-size="23" fill="{INK}">shipping in public</text>')
    s += panel_close(w, h)
    write("hero.svg", s)


# ---------- about ----------
def about():
    w, h = W, 348
    s = panel_open(w, h, "about", "tr")
    s += (f'<text x="48" y="58" font-family="{MONO}" font-size="21" font-weight="700" '
          f'fill="{LIME}">~/about</text>')
    # His LinkedIn About, verbatim (styling only — words unchanged).
    s += (f'<text x="48" y="118" font-family="{SANS}" font-size="42" font-weight="800" '
          f'fill="{INK}">Hello, I\'m Shivansh Singh,</text>'
          f'<text x="48" y="170" font-family="{SANS}" font-size="42" font-weight="800" '
          f'fill="{INK}">I study <tspan fill="{LIME}">physics</tspan>. Also '
          f'<tspan fill="{LIME}">artificial intelligence</tspan></text>'
          f'<rect x="50" y="192" width="150" height="5" rx="2.5" fill="{LIME}"/>')
    s += (f'<text x="48" y="256" font-family="{SANS}" font-size="21.5" '
          f'letter-spacing="-0.2" fill="{INK}">'
          f'Physics <tspan fill="{LIME}" font-weight="700">•</tspan> Mathematics '
          f'<tspan fill="{LIME}" font-weight="700">•</tspan> AI '
          f'<tspan fill="{LIME}" font-weight="700">|</tspan> Advanced Prompt Engineering '
          f'<tspan fill="{LIME}" font-weight="700">|</tspan> DSA in C++ '
          f'<tspan fill="{LIME}" font-weight="700">|</tspan> Advanced AI Tools '
          f'&amp; Workflows…</text>'
          f'<text x="48" y="302" font-family="{SANS}" font-size="23" font-style="italic" '
          f'fill="{MUTED}">Be curious, for the love of '
          f'<tspan fill="{LIME}" font-weight="700">Physics</tspan>.</text>')
    s += panel_close(w, h)
    write("about.svg", s)


# ---------- social cards (separate files so each is clickable) ----------
def social_card(fname, gid, label, handle, icon):
    w, h = 392, 108
    s = panel_open(w, h, gid, "flat")
    s += icon
    hsize = 25 if len(handle) <= 17 else 18
    s += (f'<text x="104" y="44" font-family="{SANS}" font-size="19" fill="{MUTED}">{label}</text>'
          f'<text x="104" y="78" font-family="{SANS}" font-size="{hsize}" font-weight="700" '
          f'fill="{INK}">{esc(handle)}</text>'
          f'<text x="{w - 52}" y="66" font-family="{MONO}" font-size="26" font-weight="700" '
          f'fill="{LIME}">-&gt;</text>')
    s += panel_close(w, h)
    write(fname, s)


def socials():
    li = (f'<rect x="28" y="26" width="56" height="56" rx="14" fill="#0a66c2"/>'
          f'<text x="56" y="66" text-anchor="middle" font-family="{SANS}" font-size="30" '
          f'font-weight="800" fill="#fff">in</text>')
    social_card("social-linkedin.svg", "sli", "LinkedIn", "Shivansh Singh", li)
    ig = ('<defs><linearGradient id="igg" x1="0" y1="1" x2="1" y2="0">'
          '<stop offset="0" stop-color="#feda75"/><stop offset="0.35" stop-color="#fa7e1e"/>'
          '<stop offset="0.65" stop-color="#d62976"/><stop offset="1" stop-color="#962fbf"/>'
          '</linearGradient></defs>'
          '<rect x="28" y="26" width="56" height="56" rx="16" fill="url(#igg)"/>'
          '<rect x="40" y="38" width="32" height="32" rx="10" fill="none" stroke="#fff" '
          'stroke-width="3.4"/>'
          '<circle cx="56" cy="54" r="8" fill="none" stroke="#fff" stroke-width="3.4"/>'
          '<circle cx="66.5" cy="43.5" r="2.4" fill="#fff"/>')
    social_card("social-instagram.svg", "sig", "Instagram", "@shivvpokhariya", ig)
    gh = (f'<circle cx="56" cy="54" r="29" fill="#161b3d" stroke="rgba(170,180,255,0.5)"/>'
          f'<path d="M40 40 L44 28 L54 36 M72 40 L68 28 L58 36" stroke="{INK}" stroke-width="4" '
          f'fill="none" stroke-linecap="round"/>'
          f'<circle cx="48" cy="54" r="3.4" fill="{INK}"/><circle cx="64" cy="54" r="3.4" fill="{INK}"/>'
          f'<path d="M48 66 Q56 71 64 66" stroke="{INK}" stroke-width="3.4" fill="none" '
          f'stroke-linecap="round"/>')
    social_card("social-github.svg", "sgh", "GitHub", "@shivvpokhariya-lgtm", gh)


# ---------- section header bars ----------
def header_bar(fname, gid, label, right):
    w, h = W, 66
    s = panel_open(w, h, gid, "flat")
    s += (f'<text x="36" y="43" font-family="{MONO}" font-size="22" font-weight="700" '
          f'fill="{LIME}">{label}</text>'
          f'<text x="{w - 36}" y="42" text-anchor="end" font-family="{SANS}" font-size="19" '
          f'fill="{MUTED}">{esc(right)}</text>'
          f'<rect x="{w - 240}" y="60" width="204" height="3" fill="{LIME}" opacity="0.7"/>')
    s += panel_close(w, h)
    write(fname, s)


# ---------- featured cards ----------
def featured_card(fname, gid, name, desc_lines, lang, lang_color, accent, cta):
    w, h = 592, 216
    s = panel_open(w, h, gid, "flat")
    s += f'<circle cx="{w - 40}" cy="-30" r="120" fill="{accent}" opacity="0.16"/>'
    s += (f'<text x="36" y="64" font-family="{SANS}" font-size="34" font-weight="800" '
          f'fill="{INK}">{esc(name)}</text>')
    for i, ln in enumerate(desc_lines):
        s += (f'<text x="36" y="{106 + i * 32}" font-family="{SANS}" font-size="22" '
              f'fill="{MUTED}">{esc(ln)}</text>')
    s += (f'<circle cx="44" cy="{h - 38}" r="8" fill="{lang_color}"/>'
          f'<text x="64" y="{h - 30}" font-family="{SANS}" font-size="21" fill="{INK}">{lang}</text>'
          f'<text x="{w - 36}" y="{h - 30}" text-anchor="end" font-family="{MONO}" '
          f'font-size="20" font-weight="700" fill="{accent}">{cta} -&gt;</text>')
    s += panel_close(w, h)
    write(fname, s)


def featured():
    header_bar("featured-header.svg", "fh", "~/featured-work",
               "physics × AI — things I built and ship")
    featured_card("card-aarthik.svg", "ca", "aarthik",
                  ["AI personal accounting assistant — money,",
                   "made visible. Information, never advice."],
                  "TypeScript", "#3178c6", "#57c8ff", "open repo")
    featured_card("card-sableshield.svg", "cs", "sableshield",
                  ["AI scam-call detection for seniors in the",
                   "first 60 seconds of a call."],
                  "Kotlin", "#a97bff", "#c792ff", "open repo")
    featured_card("card-mirai-academy.svg", "cm", "mirai-academy",
                  ["Study app with 11,704 JEE PYQs and board",
                   "papers, built with my professors."],
                  "Study app", "#8b93b8", "#ffb86b", "open repo")
    featured_card("card-mirai-progression-tracker.svg", "ct", "mirai-progression-tracker",
                  ["Student progression tracker — AKTU NEP",
                   "scheme, Supabase, faculty/student dashboards."],
                  "TypeScript", "#3178c6", "#3ddc84", "open repo")


# ---------- tools ----------
def tool_tile(x, y, bg, inner):
    return (f'<rect x="{x}" y="{y}" width="86" height="86" rx="20" fill="{bg}" '
            f'stroke="rgba(170,180,255,0.22)"/>{inner}')


def tools():
    w, h = W, 196
    s = panel_open(w, h, "tools", "flat")
    s += (f'<text x="36" y="48" font-family="{MONO}" font-size="22" font-weight="700" '
          f'fill="{LIME}">~/tools</text>'
          f'<text x="{w - 36}" y="47" text-anchor="end" font-family="{SANS}" font-size="19" '
          f'fill="{MUTED}">AI &amp; physics first, then the stack</text>')
    tiles = []
    # Python
    tiles.append(("#1b2148",
                  '<rect x="18" y="8" width="34" height="34" rx="10" fill="#3776ab"/>'
                  '<rect x="34" y="44" width="34" height="34" rx="10" fill="#ffd343"/>'
                  '<circle cx="30" cy="20" r="4" fill="#fff"/><circle cx="56" cy="66" r="4" fill="#1b2148"/>'))
    # C++
    tiles.append(("#1b2148",
                  f'<text x="43" y="58" text-anchor="middle" font-family="{SANS}" font-size="30" '
                  f'font-weight="800" fill="#659ad2">C++</text>'))
    # TypeScript
    tiles.append(("#3178c6",
                  f'<text x="43" y="60" text-anchor="middle" font-family="{SANS}" font-size="34" '
                  f'font-weight="800" fill="#fff">TS</text>'))
    # React
    orbits = "".join(
        f'<ellipse cx="43" cy="43" rx="34" ry="13" fill="none" stroke="#61dafb" '
        f'stroke-width="3" transform="rotate({a} 43 43)"/>' for a in (0, 60, 120))
    tiles.append(("#141a3d", orbits + '<circle cx="43" cy="43" r="6" fill="#61dafb"/>'))
    # Next.js
    tiles.append(("#0d0d14",
                  f'<circle cx="43" cy="43" r="30" fill="#fff"/>'
                  f'<text x="43" y="58" text-anchor="middle" font-family="{SANS}" font-size="38" '
                  f'font-weight="800" fill="#000">N</text>'))
    # Node
    hexpts = " ".join(f"{43 + 32 * math.cos(math.radians(60 * i - 90)):.0f},"
                      f"{43 + 32 * math.sin(math.radians(60 * i - 90)):.0f}" for i in range(6))
    tiles.append(("#12261a",
                  f'<polygon points="{hexpts}" fill="none" stroke="#5fa04e" stroke-width="4"/>'
                  f'<text x="43" y="53" text-anchor="middle" font-family="{SANS}" font-size="24" '
                  f'font-weight="800" fill="#8cc84b">JS</text>'))
    # Kotlin
    tiles.append(("#1b2148",
                  '<defs><linearGradient id="ktg" x1="0" y1="0" x2="1" y2="1">'
                  '<stop offset="0" stop-color="#e44857"/><stop offset="0.55" stop-color="#c711e1"/>'
                  '<stop offset="1" stop-color="#7f52ff"/></linearGradient></defs>'
                  '<path d="M22 16 H64 L44 42 L66 70 H22 Z" fill="url(#ktg)"/>'))
    # Docker
    tiles.append(("#10243d",
                  '<g fill="#2496ed">'
                  '<rect x="16" y="30" width="13" height="11"/><rect x="31" y="30" width="13" height="11"/>'
                  '<rect x="46" y="30" width="13" height="11"/><rect x="31" y="17" width="13" height="11"/>'
                  '<path d="M12 45 h58 q-3 16 -20 18 h-18 q-15 -2 -20 -18z"/></g>'))
    # Supabase
    tiles.append(("#10231c",
                  '<path d="M50 10 L24 48 H42 L34 76 L64 36 H45 Z" fill="#3ecf8e"/>'))
    # FFmpeg
    tiles.append(("#10231c",
                  f'<text x="43" y="58" text-anchor="middle" font-family="{SANS}" font-size="30" '
                  f'font-weight="800" fill="#5cb85c">FF</text>'))
    n = len(tiles)
    gap = 22
    total = n * 86 + (n - 1) * gap
    x0 = (w - total) / 2
    for i, (bg, inner) in enumerate(tiles):
        x = x0 + i * (86 + gap)
        s += f'<g transform="translate({x:.0f} 78)">{tool_tile(0, 0, bg, inner)}</g>'
    s += panel_close(w, h)
    write("tools.svg", s)


# ---------- contribution data ----------
def load_data():
    for p in [os.path.join(ROOT, "data", "contributions.json"),
              os.path.join(ROOT, "scripts", "contributions.snapshot.json")]:
        if os.path.exists(p):
            with open(p) as f:
                return json.load(f)
    raise SystemExit("no contributions data found")


def weeks_grid(days):
    """Return list of weeks, each a list of 7 day-dicts (Sun..Sat), padded."""
    from datetime import date, timedelta
    parsed = [(date.fromisoformat(d["date"]), d) for d in days]
    parsed.sort()
    start = parsed[0][0] - timedelta(days=(parsed[0][0].weekday() + 1) % 7)
    by_date = {d: v for d, v in parsed}
    weeks, cur = [], start
    end = parsed[-1][0]
    while cur <= end:
        week = []
        for i in range(7):
            d = cur + timedelta(days=i)
            week.append(by_date.get(d, {"date": d.isoformat(), "count": 0, "level": 0}))
        weeks.append(week)
        cur += timedelta(days=7)
    return weeks


# color ramp across the year: green -> yellow -> orange -> pink -> purple
RAMP = [(0.0, (46, 204, 64)), (0.35, (190, 242, 60)), (0.55, (250, 204, 21)),
        (0.72, (249, 115, 22)), (0.88, (236, 72, 153)), (1.0, (168, 85, 247))]


def ramp_color(t, level):
    for (t0, c0), (t1, c1) in zip(RAMP, RAMP[1:]):
        if t0 <= t <= t1:
            f = 0 if t1 == t0 else (t - t0) / (t1 - t0)
            rgb = tuple(round(a + (b - a) * f) for a, b in zip(c0, c1))
            break
    else:
        rgb = RAMP[-1][1]
    bright = [0.25, 0.55, 0.75, 0.92, 1.0][min(level, 4)]
    return "rgb(%d,%d,%d)" % tuple(round(c * bright) for c in rgb)


def shade(rgb_str, f):
    nums = [int(v) for v in rgb_str[4:-1].split(",")]
    return "rgb(%d,%d,%d)" % tuple(round(c * f) for c in nums)


# ---------- year in code: isometric city ----------
def year_in_code(data):
    w, h = W, 560
    s = panel_open(w, h, "yic", "flat")
    s += (f'<text x="48" y="60" font-family="{MONO}" font-size="22" font-weight="700" '
          f'fill="{LIME}">~/year-in-code</text>'
          f'<text x="46" y="138" font-family="{SANS}" font-size="76" font-weight="800" '
          f'fill="{INK}">{data["total"]:,}</text>'
          f'<text x="50" y="172" font-family="{SANS}" font-size="22" fill="{MUTED}">'
          f'contributions in the last year</text>')
    stats = [(f'{data["current_streak"]}d', "current streak"),
             (f'{data["longest_streak"]}d', "longest streak"),
             (f'{data["best_day"]["count"]}', "best day")]
    for i, (v, lab) in enumerate(stats):
        x = 50 + i * 190
        s += (f'<text x="{x}" y="{h - 64}" font-family="{SANS}" font-size="36" '
              f'font-weight="800" fill="{LIME}">{v}</text>'
              f'<text x="{x}" y="{h - 34}" font-family="{SANS}" font-size="18" '
              f'fill="{MUTED}">{lab}</text>')

    weeks = weeks_grid(data["days"])[-30:]
    nw = len(weeks)
    # isometric: week axis goes right-down, day axis goes left-down... reel: city
    # runs diagonally; week -> (+dx, +dy*0.5), day -> (-dx2, +dy2)
    tw, th = 13.0, 6.5          # tile half-extents
    ox, oy = 435, 155            # origin (first week, first day) top corner area
    max_h = 120.0
    max_count = max(1, max(d["count"] for wk in weeks for d in wk))

    def iso(wi, di):
        x = ox + (wi - di) * tw
        y = oy + (wi + di) * th
        return x, y

    # draw back-to-front: increasing wi+di
    cells = []
    for wi, wk in enumerate(weeks):
        for di, d in enumerate(wk):
            cells.append((wi + di, wi, di, d))
    cells.sort()
    for _, wi, di, d in cells:
        x, y = iso(wi, di)
        t = wi / max(1, nw - 1)
        # Bars rise in a soft wave sweeping across the city, week by week.
        # Hold-at-0 keyframes (instead of opacity="0") so static renderers
        # that ignore SMIL still show the finished city.
        begin = 0.15 + wi * 0.035 + di * 0.025

        def wave(dur):
            total = begin + dur
            hold = begin / total
            return (f'dur="{total:.2f}s" calcMode="spline" '
                    f'keyTimes="0;{hold:.3f};1" '
                    f'keySplines="0 0 1 1;0.22 0.61 0.21 1" fill="freeze"')

        if d["count"] == 0:
            # flat dark tile, fading in with the wave
            pts = f"{x},{y} {x + tw},{y + th} {x},{y + 2 * th} {x - tw},{y + th}"
            s += (f'<polygon points="{pts}" fill="#141a3d" stroke="#1d2450" '
                  f'stroke-width="0.6">'
                  f'<animate attributeName="opacity" values="0;0;1" '
                  f'{wave(0.6)}/></polygon>')
            continue
        bh = 8 + max_h * math.sqrt(min(d["count"], 30) / 30)
        top = ramp_color(t, max(1, d["level"]))
        left, right = shade(top, 0.55), shade(top, 0.78)
        rise = min(bh, 52)
        s += (f'<g>'
              f'<animate attributeName="opacity" values="0;0;1" {wave(0.75)}/>'
              f'<animateTransform attributeName="transform" type="translate" '
              f'values="0 {rise:.0f};0 {rise:.0f};0 0" {wave(0.75)}/>'
              f'<polygon points="{x - tw},{y + th} {x},{y + 2 * th} {x},{y + 2 * th - bh} '
              f'{x - tw},{y + th - bh}" fill="{left}"/>'
              f'<polygon points="{x + tw},{y + th} {x},{y + 2 * th} {x},{y + 2 * th - bh} '
              f'{x + tw},{y + th - bh}" fill="{right}"/>'
              f'<polygon points="{x},{y - bh} {x + tw},{y + th - bh} {x},{y + 2 * th - bh} '
              f'{x - tw},{y + th - bh}" fill="{top}"/></g>')

    s += mascot(1035, 315)
    s += panel_close(w, h)
    write("year-in-code.svg", s)


def mascot(cx, cy):
    """Original little builder-bot mascot (not copied from the reel)."""
    s = '<g>'
    # legs
    s += (f'<rect x="{cx - 34}" y="{cy + 118}" width="24" height="52" rx="10" fill="#232a5e"/>'
          f'<rect x="{cx + 12}" y="{cy + 118}" width="24" height="52" rx="10" fill="#232a5e"/>'
          f'<rect x="{cx - 40}" y="{cy + 164}" width="36" height="14" rx="7" fill="{LIME}"/>'
          f'<rect x="{cx + 6}" y="{cy + 164}" width="36" height="14" rx="7" fill="{LIME}"/>')
    # left arm down, right arm waving (animated)
    s += (f'<path d="M{cx - 62} {cy + 30} q-34 26 -30 66" stroke="#3b47a8" stroke-width="21" '
          f'fill="none" stroke-linecap="round"/>'
          f'<circle cx="{cx - 92}" cy="{cy + 100}" r="14" fill="#ffd9b3"/>')
    s += (f'<g><animateTransform attributeName="transform" type="rotate" '
          f'values="0 {cx + 62} {cy + 30};-16 {cx + 62} {cy + 30};0 {cx + 62} {cy + 30}" '
          f'dur="1.6s" repeatCount="indefinite"/>'
          f'<path d="M{cx + 62} {cy + 30} q36 -22 42 -62" stroke="#3b47a8" stroke-width="21" '
          f'fill="none" stroke-linecap="round"/>'
          f'<circle cx="{cx + 106}" cy="{cy - 36}" r="14" fill="#ffd9b3"/></g>')
    # body (hoodie)
    s += (f'<path d="M{cx - 66} {cy + 128} v-78 q0 -34 34 -38 h64 q34 4 34 38 v78 '
          f'q0 10 -12 10 h-108 q-12 0 -12 -10z" fill="#3b47a8"/>'
          f'<text x="{cx}" y="{cy + 78}" text-anchor="middle" font-family="{MONO}" '
          f'font-size="30" font-weight="700" fill="{LIME}">&lt;/&gt;</text>'
          f'<text x="{cx}" y="{cy + 108}" text-anchor="middle" font-family="{SANS}" '
          f'font-size="12" font-weight="700" fill="{INK}">shivvpokhariya-lgtm</text>')
    # head
    s += (f'<rect x="{cx - 14}" y="{cy - 6}" width="28" height="24" fill="#f2c79b"/>'
          f'<circle cx="{cx}" cy="{cy - 52}" r="52" fill="#ffd9b3"/>'
          # hair
          f'<path d="M{cx - 52} {cy - 58} a52 52 0 0 1 104 0 l0 -6 q-26 -22 -52 -20 '
          f'q-30 -2 -52 14z" fill="#1c1c28"/>'
          # eyes + smile
          f'<circle cx="{cx - 19}" cy="{cy - 48}" r="5" fill="#1c1c28"/>'
          f'<circle cx="{cx + 19}" cy="{cy - 48}" r="5" fill="#1c1c28"/>'
          f'<path d="M{cx - 16} {cy - 26} q16 13 32 0" stroke="#1c1c28" stroke-width="4.5" '
          f'fill="none" stroke-linecap="round"/>'
          # glasses
          f'<rect x="{cx - 38}" y="{cy - 64}" width="34" height="30" rx="9" fill="none" '
          f'stroke="#1c1c28" stroke-width="4"/>'
          f'<rect x="{cx + 4}" y="{cy - 64}" width="34" height="30" rx="9" fill="none" '
          f'stroke="#1c1c28" stroke-width="4"/>'
          f'<path d="M{cx - 4} {cy - 52} h8" stroke="#1c1c28" stroke-width="4"/>')
    s += '</g>'
    return s


# ---------- fish eating empty days ----------
def fish(data):
    w, h = W, 330
    s = panel_open(w, h, "fish", "flat")
    s += (f'<text x="48" y="56" font-family="{MONO}" font-size="22" font-weight="700" '
          f'fill="{LIME}">~/the-fish</text>'
          f'<text x="{w - 48}" y="55" text-anchor="end" font-family="{SANS}" font-size="19" '
          f'fill="{MUTED}">it only eats the empty days</text>')
    weeks = weeks_grid(data["days"])[-40:]     # last 40 weeks fits the panel
    nw = len(weeks)
    cell, gap = 21, 5
    gw = nw * (cell + gap) - gap
    x0, y0 = (w - gw) / 2, 92
    level_cols = ["#1a2150", "#14532d", "#16a34a", "#22c55e", "#4ade80"]

    # serpentine path through row centres; fish swims row by row
    dur = 26.0
    row_y = [y0 + di * (cell + gap) + cell / 2 for di in range(7)]
    x_left, x_right = x0 - 34, x0 + gw + 34
    path = f"M {x_left} {row_y[0]}"
    for di in range(7):
        end_x = x_right if di % 2 == 0 else x_left
        path += f" L {end_x} {row_y[di]}"
        if di < 6:
            path += f" Q {end_x + (26 if di % 2 == 0 else -26)} {(row_y[di] + row_y[di + 1]) / 2} {end_x} {row_y[di + 1]}"

    # arrival time fraction for a cell (approx by serpentine order)
    total_cells = nw * 7
    def arrival(wi, di):
        order = di * nw + (wi if di % 2 == 0 else nw - 1 - wi)
        return order / total_cells

    for wi, wk in enumerate(weeks):
        for di, d in enumerate(wk):
            x = x0 + wi * (cell + gap)
            y = y0 + di * (cell + gap)
            col = level_cols[min(d["level"], 4)] if d["count"] else level_cols[0]
            if d["count"] == 0:
                t = arrival(wi, di) * dur
                s += (f'<rect x="{x:.0f}" y="{y}" width="{cell}" height="{cell}" rx="5" '
                      f'fill="{col}"><animate attributeName="opacity" '
                      f'values="1;1;0.12;0.12;1" keyTimes="0;{t / dur:.3f};'
                      f'{min(1, t / dur + 0.004):.3f};0.985;1" dur="{dur}s" '
                      f'repeatCount="indefinite"/></rect>')
            else:
                s += (f'<rect x="{x:.0f}" y="{y}" width="{cell}" height="{cell}" rx="5" '
                      f'fill="{col}"/>')
    # the fish
    s += (f'<g><animateMotion dur="{dur}s" repeatCount="indefinite" rotate="auto" '
          f'path="{path}"/>'
          f'<path d="M26 0 Q6 -17 -16 -12 L-30 -24 Q-24 0 -30 24 L-16 12 Q6 17 26 0 Z" '
          f'fill="{LIME}"/>'
          f'<circle cx="13" cy="-4" r="3.6" fill="#10163a"/>'
          f'<path d="M26 0 L14 -6 M26 0 L14 6" stroke="#10163a" stroke-width="2.6" '
          f'stroke-linecap="round">'
          f'<animate attributeName="d" values="M26 0 L14 -6 M26 0 L14 6;'
          f'M26 0 L16 -1 M26 0 L16 1;M26 0 L14 -6 M26 0 L14 6" dur="0.7s" '
          f'repeatCount="indefinite"/></path></g>')
    s += (f'<text x="48" y="{h - 26}" font-family="{SANS}" font-size="19" fill="{MUTED}">'
          f'Green days are safe. Empty days get eaten. '
          f'<tspan fill="{LIME}" font-weight="700">Feed the fish less.</tspan></text>')
    s += panel_close(w, h)
    write("fish.svg", s)


def main():
    os.makedirs(ASSETS, exist_ok=True)
    data = load_data()
    hero(); about(); socials(); featured(); tools()
    year_in_code(data); fish(data)
    print("done:", data["total"], "contributions")


if __name__ == "__main__":
    main()
