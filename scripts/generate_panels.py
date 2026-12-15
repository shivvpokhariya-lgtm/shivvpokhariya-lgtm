#!/usr/bin/env python3
"""Squares profile generator v2 — Shivansh, exact @neev_buildss reel structure.
Sections: hero / about git log / stack 16 / stats+languages / streak /
projects / social pills / footer terminal. Fully red (his order 15 Dec
17:31 IST), sole exception green NVIDIA eyemark. Every panel builds itself
square by square, holds, clears, rebuilds (SMIL loop, 8s cycle).
Real GitHub data fetched 15 Dec 2026 (see PLAN.md sources). Preview only.
"""
import json, math, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
from photo_to_pixels import portrait_squares, PHOTO as PORTRAIT_PHOTO

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Live data written by scripts/update_data.py (GitHub Action, every 2h).
try:
    PROFILE = json.load(open(os.path.join(ROOT, "data", "profile.json")))
except Exception:
    PROFILE = {}
ASSETS, PREVIEW = os.path.join(ROOT, "assets"), os.path.join(ROOT, "preview")
os.makedirs(ASSETS, exist_ok=True); os.makedirs(PREVIEW, exist_ok=True)

THEMES = {
    "dark":  dict(bg="#050505", text="#f5f5f5", muted="#a3a3a3", faint="#262626",
                  accent="#ff2b2b", accent_dim="#7f1d1d", tile="#111111", border="#262626"),
    "light": dict(bg="#ffffff", text="#1c1917", muted="#78716c", faint="#fee2e2",
                  accent="#dc2626", accent_dim="#fecaca", tile="#fff5f5", border="#f0d5d5"),
}
W = 880
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
CYCLE = 8.0

def loop_anim(delay, op=1):
    # Entrance once, then static. Wave lives ONLY on pixel squares
    # (name, portrait, contribution graph) — Shivansh 15 Dec: sab kuch
    # blink nahi hona chahiye, naam/pixels mein ho animation.
    return (f'<animate attributeName="opacity" from="0" to="{op}" '
            f'begin="{delay:.2f}s" dur="0.25s" fill="freeze"/>')

def wave_anim(delay, phase):
    # Shine -> dim -> shine, phase by column so the wave travels across.
    return (f'<animate attributeName="opacity" from="0" to="1" '
            f'begin="{delay:.2f}s" dur="0.25s" fill="freeze"/>'
            f'<animate attributeName="opacity" values="1;0.72;1" '
            f'keyTimes="0;0.5;1" calcMode="spline" '
            f'keySplines="0.42 0 0.58 1;0.42 0 0.58 1" '
            f'begin="{2.0 + phase:.2f}s" dur="3.0s" repeatCount="indefinite"/>')

def sq_wave(x, y, s, fill, delay, phase, rx=2):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="{rx}" '
            f'fill="{fill}" opacity="0">{wave_anim(delay, phase)}</rect>')

def sq_shine(x, y, s, fill, delay, phase, rx=2):
    # Shine band sweeping across, like the old green contribution graph:
    # square sits at base colour, flashes bright as the band passes.
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="{rx}" '
            f'fill="{fill}" opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" '
            f'begin="{delay:.2f}s" dur="0.25s" fill="freeze"/>'
            f'<animate attributeName="fill" '
            f'values="{fill};{fill};#ffe3e3;{fill};{fill}" '
            f'keyTimes="0;0.40;0.50;0.60;1" calcMode="spline" '
            f'keySplines="0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1;0.42 0 0.58 1" '
            f'begin="{2.0 + phase:.2f}s" dur="4.0s" repeatCount="indefinite"/></rect>')

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;")

def sq(x, y, s, fill, delay=None, rx=2, op=1):
    if delay is not None:
        return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="{rx}" '
                f'fill="{fill}" opacity="0">{loop_anim(delay, op)}</rect>')
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{s}" height="{s}" rx="{rx}" fill="{fill}" opacity="{op}"/>'

def txt(x, y, s, t, size=13, fill=None, font=FONT, weight=None, anchor=None, delay=0.3):
    w = f' font-weight="{weight}"' if weight else ""
    a = f' text-anchor="{anchor}"' if anchor else ""
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}"{w}{a} '
            f'fill="{fill or t["text"]}" opacity="0">{esc(s)}{loop_anim(delay)}</text>')

FONT57 = {
 'S':["01110","10001","10000","01110","00001","10001","01110"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'I':["01110","00100","00100","00100","00100","00100","01110"],
 'V':["10001","10001","10001","10001","10001","01010","00100"],
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'N':["10001","11001","10101","10011","10001","10001","10001"],
 'G':["01110","10001","10000","10111","10001","10001","01110"],
}

def dot_text(text, x, y, cell, gap, t, delay0=0.0, step=0.012):
    out, cx, order, col_idx = [], x, 0, 0
    for ch in text:
        glyph = FONT57[ch]
        for col in range(5):
            for row in range(7):
                if glyph[row][col] == "1":
                    out.append(sq_wave(cx + col*(cell+gap), y + row*(cell+gap), cell,
                                       t["accent"], delay0 + order*step,
                                       phase=col_idx*0.07, rx=2)); order += 1
                else:
                    out.append(sq(cx + col*(cell+gap), y + row*(cell+gap), cell,
                                  t["faint"], None, rx=2, op=0.55))
            col_idx += 1
        cx += 5*(cell+gap) + cell*1.4
        col_idx += 1
    return "".join(out)

def header(label, cmd, x, y, t):
    out = sq(x, y-9, 9, t["accent"], 0.05, rx=2)
    out += txt(x+18, y, label, t, 15, font=SANS, weight="700", delay=0.1)
    if cmd:
        out += txt(x+18+len(label)*9+12, y, cmd, t, 12.5, fill=t["muted"], delay=0.15)
    return out

def svg_doc(w, h, body, t):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<rect width="{w}" height="{h}" fill="{t["bg"]}"/>'
            f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="10" fill="none" stroke="{t["border"]}"/>'
            f'{body}</svg>')

def card(x, y, w, h, t, delay=0.1):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{t["tile"]}" '
            f'stroke="{t["border"]}" opacity="0">{loop_anim(delay)}</rect>')

# ---------- 1 hero ----------
def hero(t):
    body = portrait_squares(36, 36, 237, 274)
    # portrait squares carry their own column-phase shine wave
    body += dot_text("SHIVANSH", 312, 44, 8.6, 2.8, t, 0.15)
    body += dot_text("SINGH", 312, 44+7*11.4+22, 8.6, 2.8, t, 0.85)
    body += txt(314, 44+2*(7*11.4)+86, "physics / artificial intelligence", t, 19,
                font=SANS, weight="600", delay=1.4)
    return svg_doc(W, 330, body, t)

# ---------- 2 about ----------
COMMITS = [
    ("a1f3c9e", "(HEAD -> main)", "building physics x AI — directing builds, shipping daily", "today"),
    ("7d42b10", "", "NSEP qualified — AIR 212 · qualified for INPhO", "Nov 2025"),
    ("c98e551", "", "NSEA qualified — qualified for INAO", "Nov 2025"),
    ("3b7a204", "", "CUET Physics — 99.9 percentile (240/250)", "Jun 2026"),
    ("e51d8f6", "", "BITSAT 340/390 — Physics 87/90 · LR 60/60 · English 30/30", "Jan 2026"),
    ("09c41aa", "", "built SableShield — scam-call detection for seniors", "2026"),
    ("f27b6d3", "", "working on the development of 6G for @@EYEMARK@@", "Dec 2026"),
]
EYEMARK_PATH = (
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
    'c-4.84-.6-6.492-5.936-6.492-5.936z')

def about(t):
    row_h, top = 34, 74
    h = top + len(COMMITS)*row_h + 26
    body = header("about", "git log --graph", 36, 44, t)
    x_line = 52
    body += (f'<line x1="{x_line}" y1="{top-8}" x2="{x_line}" y2="{top+(len(COMMITS)-1)*row_h}" '
             f'stroke="{t["accent"]}" stroke-width="2" opacity="0">{loop_anim(0.15, 0.65)}</line>')
    for i, (hsh, tag, msg, date) in enumerate(COMMITS):
        y = top + i*row_h
        body += sq(x_line-5, y-5, 10, t["accent"] if i == 0 else t["bg"], 0.2+i*0.18, rx=2)
        if i > 0:
            body += (f'<rect x="{x_line-5}" y="{y-5}" width="10" height="10" rx="2" fill="none" '
                     f'stroke="{t["accent"]}" stroke-width="2" opacity="0">{loop_anim(0.2+i*0.18)}</rect>')
        tx = x_line + 26
        body += txt(tx, y+4, hsh, t, 13, fill=t["muted"], delay=0.25+i*0.18); tx += 62
        if tag:
            body += txt(tx, y+4, tag, t, 13, fill=t["accent"], weight="700", delay=0.25+i*0.18); tx += 118
        if "@@EYEMARK@@" in msg:
            pre = msg.split("@@EYEMARK@@")[0]
            # Monospace advance at 13.5px = 8.1px/char; pin with textLength so
            # the eyemark lands one space after "for" in every substituted font.
            pre_w = len(pre) * 8.1
            body += (f'<text x="{tx}" y="{y+4}" font-family="{FONT}" font-size="13.5" '
                     f'textLength="{pre_w:.0f}" lengthAdjust="spacingAndGlyphs" '
                     f'fill="{t["text"]}" opacity="0">{esc(pre)}{loop_anim(0.25+i*0.18)}</text>')
            lx = tx + pre_w + 2
            body += (f'<g transform="translate({lx:.0f} {y-11}) scale(0.85)" opacity="0">'
                     f'{loop_anim(0.3+i*0.18)}<path fill="#76b900" d="{EYEMARK_PATH}"/></g>')
        else:
            body += txt(tx, y+4, msg, t, 13.5, delay=0.25+i*0.18)
        body += txt(W-36, y+4, date, t, 12, fill=t["muted"], anchor="end", delay=0.3+i*0.18)
    return svg_doc(W, h, body, t)

# ---------- 3 stack (16, red monochrome per his order) ----------
STACK = [("Python","Py"),("C++","C+"),("TypeScript","TS"),("JavaScript","JS"),
         ("React","Re"),("Next.js","N"),("Node.js","No"),("Kotlin","Kt"),
         ("Docker","Dk"),("Supabase","Sb"),("FFmpeg","Ff"),("Git","Gt"),
         ("GitHub","Gh"),("VS Code","VS"),("Antigravity","Ag"),("Linux","Lx")]
REDS = ["#dc2626","#991b1b","#b91c1c","#ef4444","#7f1d1d","#c81e1e","#a61c1c","#d62828",
        "#8f1d22","#ff2b2b","#b91c1c","#991b1b","#dc2626","#7f1d1d","#ef4444","#c81e1e"]

def stack(t):
    cols, tw, th, gap = 8, 94, 88, 10
    rows = 2
    h = 66 + rows*(th+gap) + 22
    body = header("stack", f"ls ~/stack | wc -l   {len(STACK)}", 36, 44, t)
    for i, (name, mono) in enumerate(STACK):
        x = 36 + (i % cols)*(tw+gap); y = 62 + (i//cols)*(th+gap)
        body += card(x, y, tw, th, t, 0.12+i*0.07)
        body += sq_shine(x+tw/2-17, y+13, 34, REDS[i], 0.18+i*0.07,
                        phase=(i % cols)*0.07, rx=8)
        body += txt(x+tw/2, y+36, mono, t, 14, fill="#ffffff", font=SANS, weight="800",
                    anchor="middle", delay=0.22+i*0.07)
        body += txt(x+tw/2, y+68, name, t, 11.5, font=SANS, anchor="middle", delay=0.26+i*0.07)
    return svg_doc(W, h, body, t)

# ---------- 4 stats + languages ----------
# Real, 15 Dec 2026: github-readme-stats (GitHub API) commits last year 210,
# PRs 1, issues 0, stars 0; public repos 12 (github.com profile scrape).
_s = PROFILE.get("stats", {})
STATS = [(str(_s.get("commits", 210)), "commits"), (str(_s.get("prs", 1)), "PRs"),
         (str(_s.get("issues", 0)), "issues"), (str(_s.get("stars", 0)), "stars"),
         (str(_s.get("repos", 12)), "repos")]
LANG_COLORS = ["#ff2b2b", "#fca5a5", "#ff7a66", "#991b1b", "#ffc4b8", "#7f1d1d"]
LANGS = [(name, pct, LANG_COLORS[i % len(LANG_COLORS)])
         for i, (name, pct) in enumerate(PROFILE.get("languages") or
         [("HTML", 68.45), ("JavaScript", 16.86), ("Kotlin", 9.37),
          ("Python", 4.05), ("PLpgSQL", 0.83), ("CSS", 0.45)])]

def stats_languages(t):
    h = 300
    body = header("stats", "", 36, 44, t)
    body += header("languages", "", 616, 44, t)
    # bars: sqrt scale, max 11 squares
    base_y, cell, gap = 252, 13, 3
    vals = [int(n) for n, _ in STATS]
    vmax = max(vals) or 1
    for i, ((num, label), v) in enumerate(zip(STATS, vals)):
        cx = 86 + i*104
        n = 0 if v == 0 else max(1, round(math.sqrt(v)/math.sqrt(vmax)*10))
        for k in range(n):
            shade = REDS[(k*2+i) % len(REDS)]
            body += sq_shine(cx-cell/2, base_y-(k+1)*(cell+gap), cell, shade,
                            0.2+k*0.09+i*0.05, phase=i*0.08+k*0.03, rx=2.5)
        body += txt(cx, base_y-n*(cell+gap)-12, num, t, 17, weight="700",
                    anchor="middle", delay=0.35+n*0.09)
        body += txt(cx, base_y+22, label, t, 12, fill=t["muted"], anchor="middle", delay=0.4)
    # waffle 10x10
    cells = []
    for (name, pct, col) in LANGS:
        cells += [col]*max(1, round(pct))
    cells = (cells + [LANGS[-1][2]]*100)[:100]
    wx, wy, wc, wg = 616, 66, 13, 3
    for idx, col in enumerate(cells[:100]):
        r, c = divmod(idx, 10)
        body += sq_shine(wx+c*(wc+wg), wy+r*(wc+wg), wc, col,
                        0.15+idx*0.012, phase=c*0.07, rx=2.5)
    ly = wy + 10*(wc+wg) + 16
    for i, (name, pct, col) in enumerate(LANGS):
        col_i, row_i = i % 2, i // 2
        lx = wx + col_i*132; yy = ly + row_i*19
        body += sq(lx, yy-9, 9, col, 0.5+i*0.08, rx=2)
        body += txt(lx+15, yy, f"{name} {pct:.1f}%", t, 11, delay=0.55+i*0.08)
    return svg_doc(W, h, body, t)

# ---------- 5 streak ----------
def streak(t):
    data = json.load(open(os.path.join(ROOT, "data", "contributions.json")))
    days = data["contributions"]
    total = data["total"]["lastYear"]
    longest = run = 0
    for d in days:
        run = run+1 if d["count"] > 0 else 0
        longest = max(longest, run)
    cur = 0
    for d in reversed(days):
        if d["count"] > 0: cur += 1
        else: break
    levels_dark = ["#1a0505", "#450a0a", "#7f1d1d", "#dc2626", "#ff2b2b"]
    levels_light = ["#fee2e2", "#fecaca", "#f87171", "#dc2626", "#991b1b"]
    levels = levels_dark if t["bg"] == "#050505" else levels_light
    h = 216
    body = header("streak", "", 36, 44, t)
    gx, gy, cell, gap = 74, 78, 9, 2.4
    pitch = cell + gap
    # align: first day 2025-12-14 is Sunday; columns = weeks
    import datetime
    first = datetime.date.fromisoformat(days[0]["date"])
    offset = (first.weekday() + 1) % 7  # Sunday=0
    months = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
    seen_month = set()
    for idx, d in enumerate(days):
        pos = idx + offset
        col, row = divmod(pos, 7)
        x, y = gx + col*pitch, gy + row*pitch
        # whole graph waves, empty cells included (his order: especially streak)
        body += sq_shine(x, y, cell, levels[d["level"]], 0.1+col*0.02,
                        phase=col*0.05, rx=2)
        dt = datetime.date.fromisoformat(d["date"])
        if dt.day <= 7 and dt.month not in seen_month and col > 0:
            seen_month.add(dt.month)
            body += txt(x, gy-10, months[dt.month-1], t, 10.5, fill=t["muted"], delay=0.3)
    for row, lab in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        body += txt(gx-8, gy+row*pitch+8, lab, t, 10.5, fill=t["muted"], anchor="end", delay=0.3)
    sx = 716
    for i, (num, lab) in enumerate([(str(total), "contributions"),
                                    (f"{cur}d", "current streak"),
                                    (f"{longest}d", "longest streak")]):
        yy = 96 + i*46
        body += txt(sx, yy, num, t, 24, fill=t["accent"], weight="700", delay=0.5+i*0.15)
        body += txt(sx, yy+18, lab, t, 11.5, fill=t["muted"], delay=0.55+i*0.15)
    return svg_doc(W, h, body, t)

# ---------- 6 projects ----------
PROJECTS = [
    ("aarthik", "Public", ["AI personal accounting assistant —", "money, made visible"], "JavaScript", "stars 0 · forks 1"),
    ("sableshield", "Public", ["AI scam-call detection for seniors,", "first 60 seconds of a call"], "Kotlin", "stars 0 · forks 0"),
    ("mirai-academy", "Private", ["Study app — 11,704 JEE PYQs,", "boards + JEE in one place"], "TypeScript", ""),
    ("mirai-progression-tracker", "Public", ["MSOT progression tracker —", "AKTU NEP scheme, Supabase"], "HTML", "stars 0 · forks 0"),
]

PROJECT_LINKS = {
    "aarthik": "https://github.com/shivvpokhariya-lgtm/aarthik",
    "sableshield": "https://github.com/shivvpokhariya-lgtm/sableshield",
    "mirai-academy": "https://academy.miraisot.com/#home",
    "mirai-progression-tracker": "https://github.com/shivvpokhariya-lgtm/mirai-progression-tracker",
}

def projects_header(t):
    return svg_doc(W, 64, header("projects", "gh repo list --pinned", 36, 40, t), t)

def project_card(t, i):
    name, vis, desc, lang, meta = PROJECTS[i]
    live = PROFILE.get("projects", {}).get(name)
    if live:
        meta = f"stars {live['stars']} · forks {live['forks']}"
    tw, th = 430, 128
    x, y, d = 6, 6, 0.12
    body = card(x, y, tw, th, t, d)
    body += sq(x+20, y+20, 13, t["accent"], d+0.05, rx=3)
    body += txt(x+42, y+32, name, t, 16, fill=t["accent"], weight="700", delay=d+0.08)
    pill_w = 52 if vis == "Public" else 58
    body += (f'<rect x="{x+tw-pill_w-16}" y="{y+18}" width="{pill_w}" height="20" rx="10" '
             f'fill="none" stroke="{t["accent"]}" opacity="0">{loop_anim(d+0.1)}</rect>')
    body += txt(x+tw-pill_w/2-16, y+32, vis, t, 10.5, fill=t["accent"],
                anchor="middle", delay=d+0.12)
    for j, line in enumerate(desc):
        body += txt(x+20, y+62+j*20, line, t, 13, fill=t["muted"], font=SANS, delay=d+0.15+j*0.05)
    body += sq(x+20, y+th-26, 9, t["accent"], d+0.25, rx=2)
    body += txt(x+36, y+th-17, lang, t, 12.5, fill=t["muted"], delay=d+0.28)
    if meta:
        body += txt(x+tw-20, y+th-17, meta, t, 12.5, fill=t["muted"], anchor="end", delay=d+0.3)
    return svg_doc(tw+12, th+12, body, t)

def projects(t):
    tw, th, gap = 398, 116, 12
    h = 66 + 2*(th+gap) + 22
    body = header("projects", "gh repo list --pinned", 36, 44, t)
    for i, (name, vis, desc, lang, meta) in enumerate(PROJECTS):
        x = 36 + (i % 2)*(tw+gap); y = 62 + (i//2)*(th+gap)
        d = 0.12+i*0.14
        body += card(x, y, tw, th, t, d)
        # repo icon: red square outline book glyph
        body += sq(x+20, y+18, 13, t["accent"], d+0.05, rx=3)
        body += txt(x+42, y+30, name, t, 15.5, fill=t["accent"], weight="700", delay=d+0.08)
        pill_w = 52 if vis == "Public" else 58
        body += (f'<rect x="{x+tw-pill_w-16}" y="{y+16}" width="{pill_w}" height="20" rx="10" '
                 f'fill="none" stroke="{t["accent"]}" opacity="0">{loop_anim(d+0.1)}</rect>')
        body += txt(x+tw-pill_w/2-16, y+30, vis, t, 10.5, fill=t["accent"],
                    anchor="middle", delay=d+0.12)
        for j, line in enumerate(desc):
            body += txt(x+20, y+58+j*19, line, t, 12.5, fill=t["muted"], font=SANS, delay=d+0.15+j*0.05)
        body += sq(x+20, y+th-24, 9, t["accent"], d+0.25, rx=2)
        body += txt(x+36, y+th-15, lang, t, 12, fill=t["muted"], delay=d+0.28)
        if meta:
            body += txt(x+tw-20, y+th-15, meta, t, 12, fill=t["muted"], anchor="end", delay=d+0.3)
    return svg_doc(W, h, body, t)

# ---------- 7 social pills ----------
def socials(t):
    items = [("Instagram", "@shivvpokhariya"), ("GitHub", "@shivvpokhariya-lgtm"),
             ("LinkedIn", "in/shivansh-singh"), ("Mail", "shivvpokhariya@gmail.com")]
    widths = [188, 216, 188, 232]
    gap = 12
    total_w = sum(widths) + gap*3
    x0 = (W - total_w)//2
    h = 76
    body = ""
    for i, ((name, handle), tw) in enumerate(zip(items, widths)):
        x = x0 + sum(widths[:i]) + i*gap; y = 22
        body += (f'<rect x="{x}" y="{y}" width="{tw}" height="34" rx="17" fill="{t["tile"]}" '
                 f'stroke="{t["border"]}" opacity="0">{loop_anim(0.12+i*0.12)}</rect>')
        body += sq(x+16, y+13, 9, t["accent"], 0.18+i*0.12, rx=2)
        body += txt(x+32, y+22, f"{name} · {handle}", t, 11, delay=0.22+i*0.12)
    return svg_doc(W, h, body, t)

# ---------- 8 footer terminal ----------
def footer(t):
    h = 118
    body = card(36, 18, W-72, 82, t, 0.1)
    body += txt(58, 50, "$", t, 15, fill=t["accent"], weight="700", delay=0.2)
    body += txt(76, 50, "git push origin main", t, 14, delay=0.25)
    body += txt(58, 74, "Writing objects: 100% (245/245), done.", t, 12.5,
                fill=t["muted"], delay=0.9)
    n, cell, gap = 72, 8, 2.6
    for i in range(n):
        body += sq_shine(58+i*(cell+gap), 84, cell, REDS[i % len(REDS)],
                        0.35+i*0.012, phase=i*0.04, rx=2)
    return svg_doc(W, h, body, t)

PANELS = [("hero", hero), ("about", about), ("stack", stack),
          ("stats", stats_languages), ("streak", streak),
          ("projects", projects), ("socials", socials), ("footer", footer)]

def main():
    import cairosvg
    from PIL import Image
    for theme_name, t in THEMES.items():
        pngs = []
        for name, fn in PANELS:
            suffix = "" if theme_name == "dark" else "-light"
            path = os.path.join(ASSETS, f"{name}{suffix}.svg")
            with open(path, "w") as f: f.write(fn(t))
            png = os.path.join(PREVIEW, f"{name}-{theme_name}.png")
            svg = open(path).read()
            svg = re.sub(r"<animate[^>]*/>", "", svg).replace('opacity="0"', 'opacity="1"')
            cairosvg.svg2png(bytestring=svg.encode(), write_to=png, output_width=W*2)
            pngs.append(png)
        imgs = [Image.open(p) for p in pngs]
        gap = 28
        total_h = sum(i.height for i in imgs) + gap*(len(imgs)+1)
        bg = (5, 5, 5) if theme_name == "dark" else (255, 255, 255)
        canvas = Image.new("RGB", (W*2 + gap*2, total_h), bg)
        y = gap
        for im in imgs:
            canvas.paste(im, (gap, y)); y += im.height + gap
        out = os.path.join(PREVIEW, f"full-page-{theme_name}.png")
        canvas.save(out)
        print("wrote", out, canvas.size)

if __name__ == "__main__":
    main()
