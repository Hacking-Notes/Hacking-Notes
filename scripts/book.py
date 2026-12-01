#!/usr/bin/env python3
"""Hacking Notes profile art: animated black-and-white SVGs for the GitHub profile README.

    python3 scripts/book.py          build with the numbers in DATA
    python3 scripts/book.py --live   fetch current followers and stars first

The look: notebook paper torn into a circuit board, like the Hacking Notes logo.
Writes every image to assets/book/. All text is turned into vector outlines
(Anton and JetBrains Mono in scripts/fonts, SIL OFL 1.1), so the art looks the same
on every device and needs no web fonts. Animations are plain CSS inside each SVG.
Needs: pip install fonttools uharfbuzz pillow
"""
import json
import os
import random
import sys
import urllib.request
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = Path(os.environ.get("BOOK_FONTS", ROOT / "scripts" / "fonts"))
OUT = Path(os.environ.get("BOOK_OUT", ROOT / "assets" / "book"))
USER = "Hacking-Notes"

# ------------------------------------------------------------------ content
DATA = {
    "followers": 426,
    "public_repos": 19,
    "stars": 1950,
    "cves": 15,
    "pending": 3,
    "since": 2022,
    "repo_stars": {
        "Hacker-Roadmap": 1378, "RedTeam": 237, "VulnScan": 71, "BlueTeam": 56, "Extensions": 56,
        "Bookmarks": 50, "Burp-Suite-Obsidian-Integration": 44, "ClickMe": 20,
        "Endpoint-Javascript-Explorer": 14, "CVE": 5, "BSCP": 4, "Hacking-Notes": 4, "Wayback-Crawler": 4,
        "jwt": 3, "Subdomain-Takeover": 2, "HR-Smuggler": 1, "lazy-js": 1, "dcj-action": 0,
    },
}

NOTES = [  # pages written in the hero book, one per page turn
    {"title": "Request smuggling", "lines": [
        "POST / HTTP/1.1", "Host: target.tld", "Content-Length: 30", "Transfer-Encoding: chunked", "",
        "0", "", "GET /admin HTTP/1.1"],
     "mark": (7, "GET /admin HTTP/1.1"),
     "note": ["# the back end reads this", "# as a second, hidden request"]},
    {"title": "Clickjacking", "lines": [
        '<iframe src="https://bank.tld"', '  style="opacity:0">', "</iframe>", "",
        "<button>Claim your prize</button>"],
     "mark": (1, "opacity:0"),
     "note": ["# the real page is invisible,", "# the click still lands on it"]},
    {"title": "JWT, alg none", "lines": [
        'header  {"alg":"none",', '         "typ":"JWT"}', 'payload {"user":"guest",', '         "role":"admin"}',
        "sign    (empty)"],
     "mark": (0, '"alg":"none"'),
     "note": ["# no algorithm, no signature,", "# and the server says yes"]},
]

TERMINAL = [  # (kind, text) kind: cmd = typed command, out = printed line, ls = folder + items
    ("cmd", "whoami"),
    ("out", "Security researcher. I build offensive tooling, document red and"),
    ("out", "blue team methodology, and disclose vulnerabilities responsibly."),
    ("cmd", "cat ~/.motto"),
    ("out", "True power lies in the ability to see what others cannot."),
    ("cmd", "ls ~/craft"),
    ("ls", ("offense/", "burp-suite  request-smuggling  clickjacking  xss  csrf  ssrf")),
    ("ls", ("recon/", "subdomain-enum  wayback  js-analysis  osint")),
    ("ls", ("tools/", "python  javascript  linux  http2  obsidian")),
]

CARDS = [
    {"file": "card-notes", "name": "Hacking Notes", "repo": None, "anim": "riffle",
     "desc": "Red and blue team methodology, written up for practitioners.", "foot": "hacking-notes.com"},
    {"file": "card-roadmap", "name": "Hacker Roadmap", "repo": "Hacker-Roadmap", "anim": "route",
     "desc": "Paths from zero to pro: hobbyist, bug bounty, certs, degree.", "foot": "python, guide"},
    {"file": "card-clickme", "name": "ClickMe", "repo": "ClickMe", "anim": "click",
     "desc": "Multi-step clickjacking framework to build and export PoCs.", "foot": "javascript, hacking-poc.com"},
    {"file": "card-obsidian", "name": "Burp x Obsidian", "repo": "Burp-Suite-Obsidian-Integration", "anim": "graph",
     "desc": "Turns Burp Suite findings into a linked Obsidian vault.", "foot": "python, burp extension"},
]

TOOLS = [  # (file, name, repo, what it does, language)
    ("tool-hr-smuggler", "HR-Smuggler", "HR-Smuggler", "finds HTTP request smuggling", "python"),
    ("tool-subdomain-takeover", "Subdomain-Takeover", "Subdomain-Takeover", "spots dangling subdomains", "python"),
    ("tool-jwt", "JWT", "jwt", "edits and attacks JWTs", "chrome extension"),
    ("tool-lazy-js", "lazy-js", "lazy-js", "pulls lazy-loaded JS files", "chrome extension"),
    ("tool-wayback-crawler", "Wayback-Crawler", "Wayback-Crawler", "mines archived URLs", "python"),
    ("tool-endpoint-js", "Endpoint-JS Explorer", "Endpoint-Javascript-Explorer", "lists endpoints hidden in JS", "bookmarklet"),
    ("tool-dcj-action", "DCJ-Action", "dcj-action", "exploit server for PoCs", "python"),
    ("tool-extensions", "Extensions", "Extensions", "my Chrome testing toolkit", "chrome"),
    ("tool-bookmarks", "Bookmarks", "Bookmarks", "curated hacking bookmarks", "html"),
    ("tool-vulnscan", "VulnScan", "VulnScan", "AI-assisted site scanning", "python"),
    ("tool-bscp", "BSCP", "BSCP", "Burp Suite cert exam guide", "guide"),
    ("tool-cve", "CVE", "CVE", "every CVE I have disclosed", "research"),
]

CVES = [("CVE-2024-51379", "stored xss"), ("CVE-2024-51380", "stored xss"), ("CVE-2024-51381", "csrf"),
        ("CVE-2024-51382", "csrf"), ("CVE-2024-51484", "csrf"), ("CVE-2024-51485", "csrf"),
        ("CVE-2024-51486", "stored xss"), ("CVE-2024-51487", "csrf"), ("CVE-2024-51488", "csrf"),
        ("CVE-2024-51489", "csrf"), ("CVE-2024-51490", "stored xss"), ("CVE-2024-55008", "advisory")]

CHAPTERS = [("chapter-1", "1", "whoami"), ("chapter-2", "2", "Featured work"),
            ("chapter-3", "3", "The arsenal"), ("chapter-4", "4", "Disclosures"),
            ("chapter-5", "5", "Still writing")]

LINKS = [("link-followers", "people", "{followers} followers"), ("link-website", "globe", "hacking-notes.com"),
         ("link-blog", "pen", "blog"), ("link-discord", "chat", "discord")]

# ------------------------------------------------------------------ look
PAPER, PRULE, PINK, PMUTE = "#ecebe5", "#d9d8d0", "#0b0b0b", "#6b6b66"
BLACK, WHITE, GREY, FAINT, TRACE, EDGE = "#050505", "#f2f2ef", "#9a9a9a", "#5a5a5a", "#262626", "#202020"


class Face:
    def __init__(self, key, file):
        self.file = FONTS / file
        self.key = key
        self.tt = TTFont(self.file)
        self.upem = self.tt["head"].unitsPerEm
        self.cap = getattr(self.tt["OS/2"], "sCapHeight", 0) / self.upem or 0.7
        self.hb = hb.Font(hb.Face(hb.Blob.from_file_path(str(self.file))))
        self.gs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.cache = {}

    def shape(self, s):
        if not s:
            return [], 0
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {})
        x, out = 0, []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((info.codepoint, x + pos.x_offset, pos.y_offset))
            x += pos.x_advance
        return out, x

    def width(self, s, size):
        return self.shape(s)[1] * size / self.upem

    def path(self, gid):
        if gid not in self.cache:
            pen = SVGPathPen(self.gs, ntos=lambda v: "%d" % round(v))
            self.gs[self.order[gid]].draw(pen)
            self.cache[gid] = pen.getCommands()
        return self.cache[gid]


TITLE = Face("t", "Anton.ttf")
CODE = Face("c", "JB-Regular.ttf")
BOLD = Face("b", "JB-ExtraBold.ttf")


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


class Svg:
    def __init__(self, w, h, label):
        self.w, self.h, self.label = w, h, label
        self.glyphs, self.defs, self.css, self.anim, self.body = {}, [], [], [], []
        self.n = 0

    def id(self, p="i"):
        self.n += 1
        return f"{p}{self.n}"

    def text(self, face, s, x, y, size, fill, anchor="start"):
        """Vector text. Returns (svg, left x, width)."""
        glyphs, adv = face.shape(s)
        k = size / face.upem
        width = adv * k
        if anchor == "middle":
            x -= width / 2
        elif anchor == "end":
            x -= width
        uses = []
        for gid, gx, gy in glyphs:
            d = face.path(gid)
            if not d:
                continue
            ref = f"{face.key}{gid}"
            self.glyphs[ref] = d
            uses.append(f'<use xlink:href="#{ref}" x="{gx}"' + (f' y="{gy}"' if gy else "") + "/>")
        return (f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.5f} {-k:.5f})" fill="{fill}">' + "".join(uses) + "</g>"), x, width

    def add(self, *parts):
        self.body.extend(parts)

    def render(self):
        defs = "".join(f'<path id="{k}" d="{v}"/>' for k, v in self.glyphs.items())
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{esc(self.label)}">'
                f"<title>{esc(self.label)}</title>"
                f"<style>{''.join(self.css)}@media (prefers-reduced-motion: no-preference){{{''.join(self.anim)}}}</style>"
                f"<defs>{defs}{''.join(self.defs)}</defs>" + "".join(self.body) + "</svg>")


class Clock:
    """Keyframes on one shared loop of T seconds."""

    def __init__(self, svg, T):
        self.s, self.T = svg, T

    def run(self, cls, stops, origin=None):
        name = self.s.id("k")
        seen, last = {}, ""
        for t, css, tf in stops:
            p = round(max(0.0, min(100.0, t / self.T * 100)), 3)
            seen[p] = css + (f";animation-timing-function:{tf}" if tf else "")
            last = css
        seen.setdefault(0.0, stops[0][1])
        seen.setdefault(100.0, last)
        self.s.anim.append(f"@keyframes {name}{{" + "".join(f"{p}%{{{v}}}" for p, v in sorted(seen.items())) + "}")
        o = f"transform-origin:{origin[0]:.1f}px {origin[1]:.1f}px;" if origin else ""
        self.s.anim.append(f".{cls}{{{o}animation:{name} {self.T}s linear infinite both}}")


def anim(svg, cls, frames, dur, delay=0.0, origin=None, ease="linear", repeat="infinite"):
    name = svg.id("a")
    svg.anim.append(f"@keyframes {name}{{{frames}}}")
    o = f"transform-origin:{origin[0]:.1f}px {origin[1]:.1f}px;" if origin else ""
    fill = " both" if repeat != "infinite" else ""
    svg.anim.append(f".{cls}{{{o}animation:{name} {dur:.2f}s {ease} {delay:.2f}s {repeat}{fill}}}")


def once(svg, cls, frames, dur, delay=0.0, origin=None, ease="cubic-bezier(.2,.7,.2,1)"):
    anim(svg, cls, frames, dur, delay, origin, ease, repeat="1")


def poly(points):
    return "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in points)


def fit(face, lines, width, max_size):
    return min(max_size, min(width / max(1e-6, face.width(l, 1)) for l in lines))


def wrap(face, text, size, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if face.width(t, size) > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def jag(a, b, base, amp, seed, step=(12, 24)):
    """Points of a torn edge running from a to b along one axis, wobbling around base on the other."""
    r = random.Random(seed)
    pts, t = [], a
    while t < b:
        pts.append((base + r.uniform(-amp, amp), t))
        t += r.uniform(*step)
    pts.append((base + r.uniform(-amp, amp), b))
    return pts


def edge_x(pts, y):
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        if y1 <= y <= y2:
            return x1 + (x2 - x1) * (y - y1) / max(1e-6, y2 - y1)
    return pts[-1][0]


def scan(s):
    s.defs.append('<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".03"/></pattern>')


def pulse(s, d, color=WHITE, width=2.4, dur=3.5, delay=0.0, dash=6):
    cls = s.id("p")
    s.add(f'<path class="{cls}" d="{d}" fill="none" stroke="{color}" stroke-width="{width}" pathLength="100" '
          f'stroke-dasharray="{dash} {100 - dash}" stroke-dashoffset="{dash}"/>')
    anim(s, cls, f"0%{{stroke-dashoffset:{dash}}}70%,100%{{stroke-dashoffset:-100}}", dur, delay)


def trace(s, pts, color=TRACE, pad=True):
    s.add(f'<path d="{poly(pts)}" fill="none" stroke="{color}" stroke-width="1.6"/>')
    if pad:
        x, y = pts[0]
        s.add(f'<rect x="{x - 3:.0f}" y="{y - 3:.0f}" width="6" height="6" fill="{BLACK}" stroke="#3a3a3a" stroke-width="1.6"/>')


def debris(s, rnd, n, x0, x1, y0, y1, sizes=(3, 4, 5, 7), dist=(15, 60), color=WHITE):
    for _ in range(n):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        sz = rnd.choice(sizes)
        cls = s.id("d")
        s.add(f'<rect class="{cls}" x="{x:.0f}" y="{y:.0f}" width="{sz}" height="{sz}" fill="{color}"/>')
        dur = rnd.uniform(2.5, 6.0)
        anim(s, cls, f"0%{{opacity:0;transform:translate(0,0)}}20%{{opacity:.9}}100%{{opacity:0;transform:translate({rnd.uniform(*dist):.0f}px,{rnd.uniform(-6, 6):.0f}px)}}",
             dur, -rnd.uniform(0, dur))


def reel_once(s, face, ch, x, base, size, color, n, t_land, seed, digits=True):
    """Odometer digit: spins through random digits and lands on ch, once."""
    rnd = random.Random(seed)
    capH = face.cap * size
    step = capH + 40
    w = face.width(ch, size)
    items = []
    pool = "0123456789" if digits else "#$%&@!?<>/{}[]=+*0123456789ABCDEFXZ"
    for j in range(n):
        items.append(s.text(face, rnd.choice(pool), x + w / 2, base + j * step, size, color, anchor="middle")[0])
    fin = s.text(face, ch, x, base + n * step, size, color)[0]
    cid, rc = s.id("rc"), s.id("rl")
    s.defs.append(f'<clipPath id="{cid}"><rect x="{x - 3:.1f}" y="{base - capH - 6:.1f}" width="{w + 6:.1f}" height="{capH + 12:.1f}"/></clipPath>')
    s.add(f'<g clip-path="url(#{cid})"><g class="{rc}" style="transform:translateY({-n * step}px)">{"".join(items)}{fin}</g></g>')
    once(s, rc, f"0%{{transform:translateY(0)}}100%{{transform:translateY({-n * step}px)}}", t_land, 0.2, ease=f"steps({n},end)")
    return w


def glyph_mask(lines, W, H):
    """Rasterize title lines exactly where the SVG draws them (one glyph at a time)."""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("L", (W, H), 255)
    dr = ImageDraw.Draw(im)
    for l in lines:
        font = ImageFont.truetype(str(TITLE.file), l["size"])
        glyphs, _ = TITLE.shape(l["text"])
        k = l["size"] / TITLE.upem
        for (gid, gx, gy), ch in zip(glyphs, l["text"]):
            dr.text((l["x"] + gx * k, l["base"]), ch, font=font, fill=0, anchor="ls")
    return im


# ------------------------------------------------------------------ hero: notebook paper torn into a circuit board
def hero(d):
    W, H = 1200, 500
    s = Svg(W, H, "Hacking Notes: the notebook of a security researcher, torn into code")
    rnd = random.Random(9)
    scan(s)
    s.defs.append(f'<clipPath id="panel"><rect width="{W}" height="{H}" rx="14"/></clipPath>')
    s.add(f'<g clip-path="url(#panel)"><rect width="{W}" height="{H}" fill="{PAPER}"/>')
    s.add("".join(f'<rect x="0" y="{y}" width="{W}" height="1" fill="{PRULE}"/>' for y in range(44, H, 32)))

    w1, w2 = TITLE.width("HACKING", 1), TITLE.width("NOTES", 1)
    Wt = (H - 170) / (TITLE.cap * (1 / w1 + 1 / w2))
    s1, s2 = Wt / w1, Wt / w2
    c1, c2 = TITLE.cap * s1, TITLE.cap * s2
    lines = [dict(text="HACKING", x=60, base=76 + c1, size=s1), dict(text="NOTES", x=60, base=76 + c1 + 22 + c2, size=s2)]
    words = "".join(s.text(TITLE, l["text"], l["x"], l["base"], l["size"], PINK)[0] for l in lines)
    s.add(words)
    s.defs.append(f'<clipPath id="ga"><rect x="0" y="{lines[0]["base"] - c1 * 0.7:.0f}" width="{W}" height="{c1 * 0.14:.0f}"/></clipPath>'
                  f'<clipPath id="gb"><rect x="0" y="{lines[1]["base"] - c2 * 0.4:.0f}" width="{W}" height="{c2 * 0.1:.0f}"/></clipPath>')
    for cls, a, b in [("ga", -16, 10), ("gb", 13, -7)]:
        s.add(f'<g class="{cls}" clip-path="url(#{cls})"><rect width="{W}" height="{H}" fill="{PAPER}"/>{words}</g>')
        anim(s, cls, f"0%,90%{{opacity:0;transform:translateX(0)}}90.4%{{opacity:1;transform:translateX({a}px)}}"
                     f"92%{{opacity:1;transform:translateX({b}px)}}93%,100%{{opacity:0;transform:translateX(0)}}", 8.0, 2.0, ease="steps(1,end)")
    s.add(s.text(CODE, "the notebook of a security researcher", 60, 42, 15, PMUTE)[0])
    s.add(s.text(CODE, "hacking-notes.com", 60, H - 28, 15, PMUTE)[0])

    tear = jag(-6, H + 6, 0, 14, 21)
    tear = [(470 - 70 * (y + 6) / (H + 12) + x, y) for x, y in tear]
    black = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in tear) + f" L{W + 2} {H + 6} L{W + 2} -6 Z"
    edge = poly(tear)
    s.add(f'<g class="rip"><path d="{black}" fill="{BLACK}"/><path d="{edge}" fill="none" stroke="#fff" stroke-width="3"/>')
    for k, y in enumerate(range(58, H - 20, 34)):
        xt = edge_x(tear, y) + 34
        r = rnd.random()
        xe = W + 10 if y < 300 else 740 + rnd.uniform(-20, 20)
        pts = ([(xt, y), (xt + 60, y), (xt + 78, y + 18), (xe, y + 18)] if r < 0.35 else
               [(xt, y), (xt + 130, y), (xt + 148, y - 18), (xe, y - 18)] if r < 0.7 else [(xt, y), (xe, y)])
        trace(s, pts)
        if xe < W:
            s.add(f'<rect x="{pts[-1][0] - 3:.0f}" y="{pts[-1][1] - 3:.0f}" width="6" height="6" fill="#3a3a3a"/>')
        if k % 2 == 0:
            pulse(s, poly(pts), dur=rnd.uniform(2.6, 4.4), delay=-rnd.uniform(0, 3))
    s.add("</g>")
    once(s, "rip", "0%{transform:translateX(640px)}100%{transform:translateX(0)}", 0.9, 0.15, ease="cubic-bezier(.7,0,.2,1)")

    # the letters that cross the tear turn into pixels, assemble once, then keep breaking off
    mask = glyph_mask(lines, W, H).load()
    cell = 10
    for gy in range(0, H, cell):
        for gx in range(0, W, cell):
            cx, cy = gx + 5, gy + 5
            if cx < edge_x(tear, cy) + 6:
                continue
            dark = sum(1 for dx in (2, 5, 8) for dy in (2, 5, 8) if gx + dx < W and gy + dy < H and mask[gx + dx, gy + dy] < 128)
            if dark < 5:
                continue
            cls = s.id("px")
            s.add(f'<rect class="{cls}" x="{gx + 1}" y="{gy + 1}" width="8" height="8" fill="{WHITE}"/>')
            if rnd.random() < 0.28:
                dur = rnd.uniform(2.8, 6.5)
                anim(s, cls, f"0%,{rnd.uniform(5, 40):.0f}%{{transform:translate(0,0);opacity:1}}100%{{transform:translate({rnd.uniform(20, 90):.0f}px,{rnd.uniform(-8, 8):.0f}px);opacity:0}}",
                     dur, 1.2 - rnd.uniform(0, dur), ease="cubic-bezier(.3,0,.7,1)")
            else:
                once(s, cls, f"0%{{opacity:0;transform:translate({rnd.uniform(60, 220):.0f}px,{rnd.uniform(-40, 40):.0f}px)}}100%{{opacity:1;transform:translate(0,0)}}",
                     0.7, 0.5 + rnd.uniform(0, 0.6), ease="cubic-bezier(.2,.8,.2,1)")
    debris(s, rnd, 70, 760, 1180, 70, 320)

    tg, tx, tw = s.text(CODE, "> building tools. breaking apps. documenting the craft.", W - 70, 44, 16, GREY, anchor="end")
    s.add(f'<g class="tg">{tg}</g><rect class="cur" x="{W - 64}" y="29" width="10" height="19" fill="{WHITE}"/>')
    once(s, "tg", "0%{opacity:0}100%{opacity:1}", 0.4, 1.0, ease="steps(4,end)")
    anim(s, "cur", "0%,49%{opacity:1}50%,100%{opacity:0}", 1.1, 0, ease="step-end")

    stats = [(f"{d['stars']:,}", "stars"), (str(d["followers"]), "followers"), (str(d["cves"]), "CVEs disclosed"), (str(d["since"]), "first entry")]
    for i, (val, label) in enumerate(stats):
        col, row = i % 2, i // 2
        x = 790 + col * 205
        y = 392 + row * 66
        xx = x
        for j, ch in enumerate(val):
            if ch.isdigit():
                xx += reel_once(s, BOLD, ch, xx, y, 34, WHITE, 8 + j * 2, 0.9 + i * 0.15 + j * 0.1, seed=i * 50 + j)
            else:
                svg, _, w = s.text(BOLD, ch, xx, y, 34, WHITE)
                s.add(svg)
                xx += w
        s.add(s.text(CODE, label, x, y + 22, 14, GREY)[0])
    s.add(f'<rect width="{W}" height="{H}" fill="url(#scan)"/></g>')
    s.add(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="14" fill="none" stroke="{EDGE}" stroke-width="1.5"/>')
    return s


# ------------------------------------------------------------------ small pieces
def icon(kind, x, y, s, color, sw=2.2):
    st = f'fill="none" stroke="{color}" stroke-width="{sw / s:.2f}"'
    shapes = {
        "people": f'<rect x="-8" y="-9" width="7" height="7" {st}/><path d="M-11 9 V3 H2 V9" {st}/><rect x="4" y="-8" width="6" height="6" {st}/><path d="M5 1 H12 V7" {st}/>',
        "globe": f'<rect x="-10" y="-10" width="20" height="20" {st}/><path d="M-10 0 H10 M0 -10 V10" {st}/>',
        "pen": f'<path d="M-9 9 V4 L5 -10 L10 -5 L-4 9 Z M2 -7 L7 -2" {st}/>',
        "chat": f'<path d="M-11 -8 H11 V5 H-3 L-8 10 V5 H-11 Z" {st}/>',
    }
    return f'<g transform="translate({x} {y}) scale({s})">{shapes[kind]}</g>'


def link_pill(kind, label):
    size = 22
    tw = BOLD.width(label, size)
    W, H = int(tw + 90), 60
    s = Svg(W, H, label)
    s.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="6" fill="{BLACK}" stroke="#2a2a2a" stroke-width="2"/>'
          f'<rect x="1" y="1" width="12" height="{H - 2}" rx="2" fill="{PAPER}"/>')
    s.add(icon(kind, 40, 30, 1.15, WHITE))
    s.add(s.text(BOLD, label, 64, 30 + BOLD.cap * size / 2, size, WHITE)[0])
    return s


def chapter(i, num, title):
    W, H = 1200, 112
    s = Svg(W, H, f"Chapter {num}: {title}")
    rnd = random.Random(40 + i)
    size = 60
    tw = TITLE.width(title.upper(), size)
    xt = 44 + tw + 70
    tear = jag(-4, H + 4, xt, 9, 100 + i, step=(10, 18))
    s.defs.append(f'<clipPath id="cp"><rect width="{W}" height="{H}" rx="10"/></clipPath>')
    s.add(f'<g clip-path="url(#cp)"><rect width="{W}" height="{H}" fill="{PAPER}"/>')
    s.add("".join(f'<rect x="0" y="{y}" width="{xt + 20:.0f}" height="1" fill="{PRULE}"/>' for y in range(20, H, 26)))
    s.add(s.text(CODE, f"chapter {num}", 44, 32, 15, PMUTE)[0])
    s.add(s.text(TITLE, title.upper(), 44, 92, size, PINK)[0])
    black = poly(tear) + f" L{W + 2} {H + 4} L{W + 2} -4 Z"
    s.add(f'<path d="{black}" fill="{BLACK}"/><path d="{poly(tear)}" fill="none" stroke="#fff" stroke-width="2.5"/>')
    ym = 58
    pts = [(xt + 30, ym), (W - 150, ym), (W - 132, ym - 18), (W - 60, ym - 18)]
    trace(s, pts)
    pulse(s, poly(pts), dur=4.2, delay=-i * 0.8)
    s.add(s.text(BOLD, f"{int(num):02d}", W - 40, ym - 10, 18, WHITE, anchor="end")[0])
    s.add(s.text(CODE, "/05", W - 40, ym + 22, 13, FAINT, anchor="end")[0])
    debris(s, rnd, 14, xt + 10, xt + 160, 10, H - 14, sizes=(3, 4, 5), dist=(10, 40))
    s.add("</g>")
    return s


def terminal():
    W = 1200
    lh, top, x0, size = 32, 112, 56, 19
    H = top + lh * (len(TERMINAL) + 1) + 30
    s = Svg(W, H, "whoami: security researcher who builds offensive tooling")
    T = 20.0
    clk = Clock(s, T)
    scan(s)
    s.add(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="10" fill="{BLACK}" stroke="#262626" stroke-width="1.5"/>')
    s.add(s.text(CODE, "fig. 1: a session on the author's machine", x0, 54, 16, FAINT)[0])
    s.add(s.text(CODE, "tty1", W - x0, 54, 16, FAINT, anchor="end")[0])
    s.add(f'<line x1="{x0}" x2="{W - x0}" y1="74" y2="74" stroke="#262626" stroke-width="1.5"/>')
    cw = CODE.width("M", size)
    t, end_fade = 0.6, T - 1.2
    for i, (kind, val) in enumerate(TERMINAL):
        y = top + i * lh
        g = s.id("ln")
        if kind == "cmd":
            p = s.text(BOLD, "$", x0, y, size, WHITE)[0]
            txt, _, w = s.text(CODE, val, x0 + 2 * cw, y, size, WHITE)
            cid, rc, cur = s.id("cl"), s.id("tw"), s.id("cu")
            s.defs.append(f'<clipPath id="{cid}"><rect class="{rc}" x="{x0 + 2 * cw - 1:.1f}" y="{y - 22}" width="{w + 4:.1f}" height="30"/></clipPath>')
            s.add(f'<g class="{g}">{p}<g clip-path="url(#{cid})">{txt}</g>'
                  f'<rect class="{cur}" x="{x0 + 2 * cw:.1f}" y="{y - 17}" width="{cw:.1f}" height="21" fill="{WHITE}"/></g>')
            dur = len(val) * 0.075
            clk.run(rc, [(0, "transform:scaleX(0)", None), (t + 0.35, "transform:scaleX(0)", f"steps({len(val)},end)"),
                         (t + 0.35 + dur, "transform:scaleX(1)", None)], origin=(x0 + 2 * cw - 1, y))
            clk.run(cur, [(0, "opacity:0;transform:translateX(0px)", None), (t, "opacity:1;transform:translateX(0px)", None),
                          (t + 0.35, "opacity:1;transform:translateX(0px)", f"steps({len(val)},end)"),
                          (t + 0.35 + dur, f"opacity:1;transform:translateX({w:.1f}px)", None),
                          (t + 0.55 + dur, f"opacity:0;transform:translateX({w:.1f}px)", None)])
            clk.run(g, [(0, "opacity:0", None), (t, "opacity:0", None), (t + 0.01, "opacity:1", None),
                        (end_fade, "opacity:1", None), (end_fade + 0.6, "opacity:0", None)])
            t += 0.6 + dur + 0.25
        else:
            if kind == "out":
                svg = s.text(CODE, val, x0, y, size, GREY)[0]
            else:
                folder, items = val
                svg = s.text(BOLD, folder, x0, y, size, WHITE)[0] + s.text(CODE, items, x0 + 10 * cw, y, size, GREY)[0]
            s.add(f'<g class="{g}">{svg}</g>')
            clk.run(g, [(0, "opacity:0", None), (t, "opacity:0", None), (t + 0.01, "opacity:1", None),
                        (end_fade, "opacity:1", None), (end_fade + 0.6, "opacity:0", None)])
            t += 0.12
            if i + 1 < len(TERMINAL) and TERMINAL[i + 1][0] == "cmd":
                t += 0.6
    y = top + len(TERMINAL) * lh
    p = s.text(BOLD, "$", x0, y, size, WHITE)[0]
    s.add(f'<g class="lastp">{p}<rect class="blink" x="{x0 + 2 * cw:.1f}" y="{y - 17}" width="{cw:.1f}" height="21" fill="{WHITE}"/></g>')
    clk.run("lastp", [(0, "opacity:0", None), (t, "opacity:0", None), (t + 0.01, "opacity:1", None),
                      (end_fade, "opacity:1", None), (end_fade + 0.6, "opacity:0", None)])
    anim(s, "blink", "0%,49%{opacity:1}50%,100%{opacity:0}", 1.1, 0, ease="step-end")
    s.add(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="9" fill="url(#scan)"/>')
    return s


def card(c, d, idx):
    W, H = 600, 340
    s = Svg(W, H, c["name"])
    rnd = random.Random(70 + idx)
    s.defs.append(f'<clipPath id="cc"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10"/></clipPath>')
    s.add(f'<g clip-path="url(#cc)"><rect width="{W}" height="{H}" fill="{BLACK}"/>')
    tear = [(y, x) for x, y in jag(-4, W + 4, 104, 8, 300 + idx, step=(10, 20))]
    paper = f"M-4 -4 L{W + 4} -4 " + " ".join(f"L{x:.0f} {y:.0f}" for x, y in reversed(tear)) + " Z"
    s.add(f'<path d="{paper}" fill="{PAPER}"/>' + "".join(f'<rect x="0" y="{y}" width="{W}" height="1" fill="{PRULE}"/>' for y in (36, 68)))
    s.add(f'<path d="{poly(tear)}" fill="none" stroke="#fff" stroke-width="2.5"/>')
    s.add(s.text(TITLE, c["name"].upper(), 28, 74, 46, PINK)[0])
    if c["repo"]:
        n = d["repo_stars"].get(c["repo"], 0)
        num, x, w = s.text(BOLD, f"{n:,}", W - 28, 70, 20, PINK, anchor="end")
        s.add(num, s.text(CODE, "stars", W - 28, 40, 13, PMUTE, anchor="end")[0])
    for k, line in enumerate(wrap(CODE, c["desc"], 16, 300)[:3]):
        s.add(s.text(CODE, line, 28, 152 + k * 26, 16, WHITE)[0])
    s.add(s.text(CODE, c["foot"], 28, H - 26, 13, FAINT)[0])
    s.add(card_anim(s, c["anim"], 470, 226))
    debris(s, rnd, 8, 100, 560, 114, 124, sizes=(3, 4), dist=(10, 30))
    s.add("</g>")
    s.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="10" fill="none" stroke="{EDGE}" stroke-width="2"/>')
    return s


def card_anim(s, kind, cx, cy):
    ink, mute, bg = WHITE, "#4a4a4a", BLACK
    st = f'fill="none" stroke="{ink}" stroke-width="2.4"'
    if kind == "riffle":
        pl = f"M{cx} {cy - 40} L{cx - 74} {cy - 40} L{cx - 74} {cy + 42} L{cx} {cy + 42} Z"
        pr = f"M{cx} {cy - 40} L{cx + 74} {cy - 40} L{cx + 74} {cy + 42} L{cx} {cy + 42} Z"
        sto = f'stroke="{ink}" stroke-width="2.4"'
        out = f'<path d="{pl}" fill="{bg}" {sto}/><path d="{pr}" fill="{bg}" {sto}/>'
        out += "".join(f'<rect x="{cx - 62}" y="{cy - 28 + k * 13}" width="{rw}" height="4" fill="{mute}"/>' for k, rw in enumerate([44, 36, 48, 28, 40]))
        out += "".join(f'<rect x="{cx + 12}" y="{cy - 28 + k * 13}" width="{rw}" height="4" fill="{mute}"/>' for k, rw in enumerate([38, 50, 32, 46, 24]))
        for k in range(3):
            cls = s.id("lf")
            out += f'<g class="{cls}"><path d="{pr}" fill="{bg}" {sto}/></g>'
            anim(s, cls, f"0%,{k * 20}%{{transform:scaleX(1);opacity:1}}{k * 20 + 30}%{{transform:scaleX(-1);opacity:1}}{k * 20 + 31}%,100%{{transform:scaleX(-1);opacity:0}}",
                 4.8, 0, origin=(cx, cy), ease="cubic-bezier(.45,0,.55,1)")
        return out
    if kind == "route":
        pts = [(cx - 82, cy + 56), (cx - 82, cy + 18), (cx - 28, cy + 18), (cx - 28, cy - 18), (cx + 30, cy - 18), (cx + 30, cy - 52), (cx + 84, cy - 52)]
        out = f'<path d="{poly(pts)}" fill="none" stroke="{mute}" stroke-width="2" stroke-dasharray="4 6"/>'
        out += f'<path class="rt" d="{poly(pts)}" {st} pathLength="1" stroke-dasharray="1 1"/>'
        anim(s, "rt", "0%{stroke-dashoffset:1}55%,85%{stroke-dashoffset:0;opacity:1}100%{stroke-dashoffset:0;opacity:0}", 6, 0, ease="steps(24,end)")
        for k, (x, y) in enumerate(pts[::2] + [pts[-1]]):
            cls = s.id("nd")
            out += f'<rect x="{x - 7}" y="{y - 7}" width="14" height="14" fill="{bg}" stroke="{mute}" stroke-width="2"/><rect class="{cls}" x="{x - 7}" y="{y - 7}" width="14" height="14" fill="{ink}"/>'
            on = 4 + k * 13
            anim(s, cls, f"0%,{on}%{{opacity:0}}{on + 2}%,85%{{opacity:1}}100%{{opacity:0}}", 6)
        return out
    if kind == "click":
        bx, by = cx - 58, cy - 6
        out = f'<rect x="{bx}" y="{by}" width="116" height="42" rx="3" fill="{ink}"/>'
        out += s.text(BOLD, "CLAIM", cx, by + 21 + BOLD.cap * 8, 16, bg, anchor="middle")[0]
        out += (f'<g class="fr"><rect x="{cx - 84}" y="{cy - 70}" width="168" height="124" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="6 5"/>'
                f'<rect x="{cx - 64}" y="{by + 2}" width="128" height="38" fill="none" stroke="{ink}" stroke-width="2" stroke-dasharray="3 3"/></g>')
        anim(s, "fr", "0%,10%{opacity:0;transform:translateY(-18px)}25%,80%{opacity:1;transform:translateY(0)}92%,100%{opacity:0;transform:translateY(0)}", 5, 0, ease="steps(8,end)")
        out += (f'<g class="mouse"><path d="M0 0 L0 26 L7 20 L12 31 L17 29 L12 18 L21 18 Z" fill="{ink}" stroke="{bg}" stroke-width="2" '
                f'transform="translate({cx + 4} {by + 16})"/></g>')
        anim(s, "mouse", "0%,20%{transform:translate(70px,50px)}45%{transform:translate(0,0)}50%{transform:translate(0,0) scale(.86)}55%,80%{transform:translate(0,0) scale(1)}100%{transform:translate(70px,50px)}",
             5, 0, origin=(cx + 4, by + 16), ease="cubic-bezier(.5,0,.3,1)")
        out += f'<rect class="rip2" x="{cx - 18}" y="{by - 6}" width="44" height="44" fill="none" stroke="{ink}" stroke-width="2.5"/>'
        anim(s, "rip2", "0%,49%{opacity:0;transform:scale(.2)}50%{opacity:1;transform:scale(.2)}70%,100%{opacity:0;transform:scale(1.5)}", 5, 0, origin=(cx + 4, by + 16), ease="steps(6,end)")
        return out
    if kind == "graph":
        nodes = [(cx, cy), (cx - 70, cy - 46), (cx + 64, cy - 58), (cx + 78, cy + 28), (cx - 20, cy + 64), (cx - 82, cy + 22), (cx + 18, cy - 74)]
        edges = [(0, 1), (0, 2), (0, 3), (0, 4), (0, 5), (1, 6), (2, 6), (3, 4), (1, 5)]
        out = ""
        for k, (a, b) in enumerate(edges):
            cls = s.id("ed")
            (x1, y1), (x2, y2) = nodes[a], nodes[b]
            out += f'<path class="{cls}" d="M{x1} {y1} L{x2} {y2}" stroke="{ink}" stroke-width="2" pathLength="1" stroke-dasharray="1 1"/>'
            on = 6 + k * 6
            anim(s, cls, f"0%,{on}%{{stroke-dashoffset:1}}{on + 8}%,86%{{stroke-dashoffset:0;opacity:1}}100%{{stroke-dashoffset:0;opacity:0}}", 6, 0, ease="ease-out")
        for k, (x, y) in enumerate(nodes):
            r = 10 if k == 0 else 6
            out += f'<rect x="{x - r}" y="{y - r}" width="{2 * r}" height="{2 * r}" fill="{bg}" stroke="{ink}" stroke-width="2.4"/>'
        out += f'<rect class="core" x="{cx - 4}" y="{cy - 4}" width="8" height="8" fill="{ink}"/>'
        anim(s, "core", "0%,100%{opacity:1}50%{opacity:.15}", 1.2, 0, ease="steps(2,end)")
        return out
    return ""


def tool(t, d, idx):
    file, name, repo, what, lang = t
    W, H = 400, 150
    s = Svg(W, H, f"{name}: {what}")
    rnd = random.Random(500 + idx)
    s.defs.append(f'<clipPath id="tc"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="8"/></clipPath>')
    s.add(f'<g clip-path="url(#tc)"><rect width="{W}" height="{H}" fill="{BLACK}"/>')
    tear = jag(-4, H + 4, 22, 5, 900 + idx, step=(8, 14))
    strip = "M-4 -4 " + " ".join(f"L{x:.0f} {y:.0f}" for x, y in tear) + f" L-4 {H + 4} Z"
    s.add(f'<g class="sp"><path d="{strip}" fill="{PAPER}"/><path d="{poly(tear)}" fill="none" stroke="#fff" stroke-width="2"/></g>')
    once(s, "sp", "0%{transform:translateX(-30px)}100%{transform:translateX(0)}", 0.5, 0.1 + idx * 0.07, ease="steps(5,end)")
    s.add(f'<g class="tx">{s.text(BOLD, name, 48, 52, 22, WHITE)[0]}{s.text(CODE, what, 48, 86, 15, GREY)[0]}')
    n = d["repo_stars"].get(repo, 0)
    meta = f"[{lang}]" + (f"  {n:,} stars" if n >= 10 else "")
    s.add(s.text(CODE, meta, 48, 122, 13, FAINT)[0], "</g>")
    once(s, "tx", "0%{opacity:0}100%{opacity:1}", 0.4, 0.3 + idx * 0.07, ease="steps(4,end)")
    debris(s, rnd, 3, 25, 31, 10, H - 14, sizes=(3, 4), dist=(4, 12))
    s.add("</g>")
    s.add(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="8" fill="none" stroke="{EDGE}" stroke-width="2"/>')
    return s


def ledger(d):
    W, H = 1200, 520
    s = Svg(W, H, f"{d['cves']} CVEs disclosed, {d['pending']} pending")
    T = 16.0
    clk = Clock(s, T)
    rnd = random.Random(77)
    s.defs.append(f'<clipPath id="lc"><rect width="{W}" height="{H}" rx="12"/></clipPath>')
    s.add(f'<g clip-path="url(#lc)"><rect width="{W}" height="{H}" fill="{PAPER}"/>')
    s.add("".join(f'<rect x="0" y="{y}" width="{W}" height="1" fill="{PRULE}"/>' for y in range(96, 400, 44)))
    s.add(s.text(CODE, "# found, reported, and published with a CVE ID", 56, 58, 17, PMUTE)[0])
    s.add(s.text(BOLD, f"{d['cves']} disclosed / {d['pending']} pending", W - 56, 58, 17, PINK, anchor="end")[0])
    s.add(f'<rect x="56" y="78" width="{W - 112}" height="3" fill="{PINK}"/>')
    cols = [(56, 560), (640, 1144)]
    rows = (len(CVES) + 1) // 2
    for i, (cve, kind) in enumerate(CVES):
        col, row = divmod(i, rows)
        x0, x1 = cols[col]
        y = 130 + row * 44
        a, _, w = s.text(BOLD, cve, x0, y, 20, PINK)
        b, bx, _ = s.text(CODE, kind, x1, y, 17, PMUTE, anchor="end")
        dots = "".join(f'<rect x="{x:.0f}" y="{y - 4}" width="2" height="2" fill="#a9a8a1"/>' for x in range(int(x0 + w + 14), int(bx - 10), 8))
        s.add(a, b, dots)
        bc = s.id("rd")
        s.add(f'<rect class="{bc}" x="{x0 - 5}" y="{y - 20}" width="{w + 10:.1f}" height="26" fill="{PINK}"/>')
        tr = 0.8 + i * 0.3
        tb = T - 1.4 + i * 0.05
        clk.run(bc, [(0, "transform:scaleX(1)", None), (tr, "transform:scaleX(1)", "steps(8,end)"), (tr + 0.32, "transform:scaleX(0)", None),
                     (tb, "transform:scaleX(0)", "steps(4,end)"), (tb + 0.2, "transform:scaleX(1)", None)], origin=(x0 + w + 5, y))
    tear = [(y, x) for x, y in jag(-4, W + 4, 420, 10, 1234, step=(12, 24))]
    black = f"M-4 {H + 4} L-4 {tear[0][1]:.0f} " + " ".join(f"L{x:.0f} {y:.0f}" for x, y in tear) + f" L{W + 4} {H + 4} Z"
    s.add(f'<path d="{black}" fill="{BLACK}"/><path d="{poly(tear)}" fill="none" stroke="#fff" stroke-width="2.5"/>')
    for k, line in enumerate(["# bug bounty reports filed with search engines, governments,",
                              "# domain providers, hotel chains and domain registrars"]):
        s.add(s.text(CODE, line, 56, 466 + k * 28, 17, WHITE if k == 0 else WHITE)[0])
    debris(s, rnd, 26, 40, 1160, 436, 452, sizes=(3, 4, 5), dist=(10, 40))
    s.add("</g>")
    s.add(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="12" fill="none" stroke="{EDGE}" stroke-width="1.5"/>')
    return s


def colophon():
    W, H = 1200, 260
    s = Svg(W, H, "True power lies in the ability to see what others cannot.")
    rnd = random.Random(31)
    scan(s)
    s.add(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="10" fill="{BLACK}" stroke="#262626" stroke-width="1.5"/>')
    motto = "True power lies in the ability to see what others cannot."
    size = fit(BOLD, [motto], W - 300, 27)
    tw = BOLD.width(motto, size)
    sx0, sx1, sy0, sy1 = (W - tw) / 2 - 40, (W + tw) / 2 + 60, 62, 148
    top = jag(sx0, sx1, sy0, 5, 61, step=(10, 18))
    right = jag(sy0, sy1, sx1, 9, 62, step=(8, 14))
    bot = jag(sx0, sx1, sy1, 5, 63, step=(10, 18))
    left = jag(sy0, sy1, sx0, 4, 64, step=(8, 14))
    scrap = ("M" + " L".join(f"{x:.0f} {y:.0f}" for y, x in top) + " L" + " L".join(f"{x:.0f} {y:.0f}" for x, y in right)
             + " L" + " L".join(f"{x:.0f} {y:.0f}" for y, x in reversed(bot)) + " L" + " L".join(f"{x:.0f} {y:.0f}" for x, y in reversed(left)) + " Z")
    s.add(f'<g transform="rotate(-1.2 600 105)"><path d="{scrap}" fill="{PAPER}"/>'
          + "".join(f'<rect x="{sx0:.0f}" y="{y}" width="{tw + 100:.0f}" height="1" fill="{PRULE}" clip-path="none"/>' for y in (82, 128))
          + s.text(BOLD, motto, W / 2 + 10, 114, size, PINK, anchor="middle")[0]
          + f'<rect class="blink" x="{(W + tw) / 2 + 18:.0f}" y="{114 - BOLD.cap * size - 2:.0f}" width="{size * 0.55:.0f}" height="{BOLD.cap * size + 6:.0f}" fill="{PINK}"/></g>')
    anim(s, "blink", "0%,49%{opacity:1}50%,100%{opacity:0}", 1.1, 0, ease="step-end")
    debris(s, rnd, 40, sx1 - 10, sx1 + 140, 60, 160, sizes=(3, 4, 5, 6), dist=(15, 60))
    s.add(s.text(CODE, "hacking notes. first entry 2022. still being written.", W / 2, 206, 16, FAINT, anchor="middle")[0])
    for side in (-1, 1):
        x_end = 600 + side * 300
        pts = [(600 + side * 580, 224), (x_end, 224)]
        trace(s, pts, pad=False)
        pulse(s, poly(pts), dur=3.6, delay=-1.2 if side > 0 else 0)
    s.add(f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="9" fill="url(#scan)"/>')
    return s


# ------------------------------------------------------------------ build
def live(d):
    tok = os.environ.get("GITHUB_TOKEN", "")
    hdr = {"Accept": "application/vnd.github+json", "User-Agent": "hacking-notes-book"}
    if tok:
        hdr["Authorization"] = f"Bearer {tok}"

    def get(url):
        with urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=30) as r:
            return json.load(r)

    u = get(f"https://api.github.com/users/{USER}")
    repos = get(f"https://api.github.com/users/{USER}/repos?per_page=100")
    d["followers"] = u["followers"]
    d["public_repos"] = u["public_repos"]
    d["repo_stars"] = {r["name"]: r["stargazers_count"] for r in repos}
    d["stars"] = sum(r["stargazers_count"] for r in repos if not r["fork"])
    return d


def build(d, only=None):
    OUT.mkdir(parents=True, exist_ok=True)
    makers = {"hero": lambda: hero(d), "terminal": terminal, "disclosures": lambda: ledger(d), "colophon": colophon}
    for i, (f, num, title) in enumerate(CHAPTERS):
        makers[f] = (lambda i=i, num=num, title=title: chapter(i, num, title))
    for f, kind, label in LINKS:
        makers[f] = (lambda kind=kind, label=label: link_pill(kind, label.format(**d)))
    for i, c in enumerate(CARDS):
        makers[c["file"]] = (lambda c=c, i=i: card(c, d, i))
    for i, t in enumerate(TOOLS):
        makers[t[0]] = (lambda t=t, i=i: tool(t, d, i))
    count = 0
    for name, make in makers.items():
        if only and name not in only:
            continue
        (OUT / f"{name}.svg").write_text(make().render(), encoding="utf-8")
        count += 1
    print(f"wrote {count} files to {OUT}")


if __name__ == "__main__":
    data = dict(DATA)
    if "--live" in sys.argv:
        data = live(data)
    only = None
    if "--only" in sys.argv:
        only = set(sys.argv[sys.argv.index("--only") + 1].split(","))
    build(data, only)
