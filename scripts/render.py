"""Draws every README image from data/profile.json. Standard library only."""
import json
import re
from datetime import date, timedelta

import sprites as sp
from pixel import BG, BORDER, FONT, GREEN, INK, MUTED, ROOT, Art, Type, clean, document, heading, panel, wrap

W = 840
LANG = {
    "JavaScript": "#f1e05a", "Python": "#4584b6", "CSS": "#8250df", "HTML": "#e34c26",
    "TypeScript": "#3178c6", "Shell": "#89e051", "Jupyter Notebook": "#da5b0b", "SQL": "#e38c00",
    "Java": "#b07219", "Go": "#00add8", "Rust": "#dea584", "C": "#8b949e", "C++": "#f34b7d",
}
HEAT = ["#222b36", "#0e4429", "#006d32", "#26a641", "#39d353"]


# Monitor type: font and scale, then line height and scroll speed in pixels.
TYPE = {"code": ("6x12", 1.2), "log": ("6x12", 1.44)}
CODE, LOG = (14, 12, 10), (18, 11, 30)      # and the left margin; the log starts clear of my head


def color_of(lang):
    return LANG.get(lang, "#8b949e")


KEYWORDS = set("""def class return if elif else for while in not and or is None True False import from as with raise try
except yield lambda pass self function const let export async await new null undefined true false of continue break""".split())
TOKEN = re.compile(r"(?P<comment>#.*|//.*|/\*.*)|(?P<string>\"[^\"]*\"?|'[^']*'?|`[^`]*`?)|(?P<number>\b\d[\d_.]*\b)"
                   r"|(?P<word>[A-Za-z_]\w*)|(?P<other>\s+|.)")


def highlight(line):
    """Split one line of Python or JavaScript into coloured pieces."""
    out, before = [], ""
    for m in TOKEN.finditer(line):
        text, kind = m.group(), m.lastgroup
        if kind == "word":
            color = "#ff7b72" if text in KEYWORDS else "#d2a8ff" if before in ("def", "class", "function") or line[m.end():m.end() + 1] == "(" else "#e6edf3"
            before = text
        else:
            color = {"comment": "#8b949e", "string": "#a5d6ff", "number": "#ffa657"}.get(kind, "#b1bac4")
        out.append((text, color))
    return out


def screen(t, name, x, y, w, h, rows, font, scale, step, speed, pad):
    """A monitor's picture: rows of coloured text that scroll up for ever."""
    cw, height, body = FONT[font]["w"] * scale, 0, ""
    for row in rows:
        left = x + pad
        for text, color in row:
            room_left = int((x + w - left) / cw)
            if text.strip() and room_left > 0:
                body += t.line(round(left, 1), y + 8 + height, text[:room_left], color, font, scale)
            left += len(text) * cw
        height += step if row else step // 2
    # The rows are drawn twice, so the loop has no seam.
    svg = (f'<clipPath id="c-{name}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath>'
           f'<g clip-path="url(#c-{name})"><g class="{name}"><g id="{name}">{body}</g><use href="#{name}" y="{height}"/></g></g>')
    css = (f"@keyframes {name}{{to{{transform:translateY(-{height}px)}}}}"
           f".{name}{{animation:{name} {round(height / speed)}s steps({height // 2}) infinite}}")
    return svg, css


def skyline():
    """Two rows of towers against the sky, and the lights that switch on and off."""
    far, near, lit = Art(), Art(), Art()
    base = 58
    for x, w, h in ((6, 9, 28), (17, 7, 36), (27, 10, 25), (40, 7, 39), (50, 9, 30), (62, 8, 37), (73, 8, 29), (83, 7, 41),
                    (94, 9, 31), (106, 7, 38), (117, 10, 27), (130, 7, 40), (141, 9, 30), (153, 6, 35), (161, 6, 27)):
        far.rect(x, base - h, w, h, "#7fa6cf")
        far.rect(x + w - 2, base - h, 2, h, "#6f96c1")
        for yy in range(base - h + 3, base, 4):
            far.rect(x + 1, yy, w - 4, 1, "#93b8dd")
    # x, width, height, wall, shade, windows
    towers = [
        (5, 11, 38, "#3d5273", "#2f4160", "#ffe08a"), (17, 9, 29, "#8a4f43", "#6e3b32", "#ffe9b0"),
        (28, 13, 41, "#475d80", "#384b6b", "#cfe6ff"), (43, 9, 32, "#2f3f5c", "#24324b", "#ffe08a"),
        (54, 11, 36, "#6b7a90", "#55637a", "#ffe9b0"), (67, 13, 40, "#34486a", "#283a57", "#ffe08a"),
        (90, 11, 37, "#475d80", "#384b6b", "#cfe6ff"), (103, 10, 30, "#8a4f43", "#6e3b32", "#ffe9b0"),
        (114, 13, 42, "#2f3f5c", "#24324b", "#ffe08a"), (129, 10, 33, "#6b7a90", "#55637a", "#ffe9b0"),
        (141, 12, 39, "#3d5273", "#2f4160", "#ffe08a"), (155, 11, 31, "#475d80", "#384b6b", "#cfe6ff"),
    ]
    for i, (x, w, h, wall, shade, glass) in enumerate(towers):
        top = base - h
        near.rect(x, top, w, h, wall).rect(x + w - 2, top, 2, h, shade).rect(x, top, w, 1, shade)
        for j, yy in enumerate(range(top + 3, base, 3)):
            for k, xx in enumerate(range(x + 1, x + w - 2, 2)):
                on = (i * 7 + j * 5 + k * 3 + j * k) % 5
                near.rect(xx, yy, 1, 2 if i % 3 == 2 else 1, glass if on < 2 else shade)
                if on == 2 and (i + j + k) % 3 == 0:
                    lit.rect(xx, yy, 1, 2 if i % 3 == 2 else 1, glass)
    # Rooftops: a stepped tower with a mast, a spire, a slanted roof, a water tank, a dome.
    near.rect(31, 14, 7, 3, "#475d80").rect(33, 11, 3, 3, "#475d80").rect(34, 6, 1, 5, "#384b6b")
    near.rect(117, 13, 7, 3, "#2f3f5c").rect(119, 10, 3, 3, "#3d5273").rect(120, 6, 1, 4, "#24324b")
    for i in range(6):
        near.rect(67 + i * 2, 17 - i, 13 - i * 2, 1, "#34486a")
    near.rect(20, 25, 4, 3, "#5b4636").rect(19, 24, 6, 1, "#46352a").rect(20, 28, 1, 1, "#46352a").rect(23, 28, 1, 1, "#46352a")
    near.rect(143, 17, 8, 2, "#3d5273").rect(144, 16, 6, 1, "#3d5273").rect(146, 13, 1, 3, "#2f4160")
    near.rect(93, 19, 5, 2, "#384b6b").rect(106, 26, 3, 2, "#6e3b32").rect(57, 20, 4, 2, "#55637a")
    beacon = Art().rect(34, 5, 1, 1, "#ff4d4d").rect(120, 5, 1, 1, "#ff4d4d")
    return far, near, lit, beacon


def room(d):
    P, t, H = 4, Type(), 520              # one art pixel is 4 SVG pixels: 210 x 130
    wall, wall2, floor, floor2 = "#232c40", "#273147", "#4b362b", "#3c2a21"
    wood, wood2, dark = "#7a5236", "#5a3b27", "#10151d"

    def g(cls, art):
        return f'<g class="{cls}">{art.svg(P)}</g>'

    back = Art().rect(0, 0, 210, 110, wall)
    for x in range(0, 210, 14):
        back.rect(x, 0, 7, 110, wall2)
    back.rect(0, 107, 210, 3, wood2).rect(0, 110, 210, 20, floor)
    for j, y in enumerate((114, 119, 124)):
        back.rect(0, y, 210, 1, floor2)
        for x in range(12 + j * 17, 210, 47):
            back.rect(x, y - 4, 1, 4, floor2)
    back.rect(3, 2, 166, 58, dark).rect(5, 4, 162, 54, "#8fd0ff")
    sun = Art().rect(47, 6, 6, 8, "#ffd84d").rect(46, 7, 8, 6, "#ffd84d")
    cloud = Art().rect(0, 2, 14, 3, "#ffffff").rect(3, 0, 7, 2, "#ffffff")
    far, near, lit, beacon = skyline()
    frame = Art().rect(58, 4, 2, 54, dark).rect(112, 4, 2, 54, dark).rect(1, 60, 170, 3, wood).rect(1, 62, 170, 1, wood2)

    # Right-hand wall: clock, books, Spider-Man.
    right = Art().rect(185, 6, 9, 13, dark).rect(183, 8, 13, 9, dark).rect(184, 7, 11, 11, dark)
    right.rect(186, 8, 7, 9, "#f4ead7").rect(185, 9, 9, 7, "#f4ead7").rect(189, 9, 1, 4, dark).rect(189, 12, 3, 1, dark)
    for y in (43, 69):
        right.rect(174, y, 33, 2, wood).rect(174, y + 2, 33, 1, wood2)
    x = 176
    for i, lang in enumerate(d["languages"][:6]):
        w, h = [(6, 14), (5, 12), (4, 13), (4, 11), (4, 12), (4, 10)][i]
        if x + w > 206:
            break
        right.rect(x, 43 - h, w, h, color_of(lang)).rect(x, 45 - h, w, 1, "#1b1f27").rect(x, 41, w, 1, "#1b1f27")
        x += w + 1
    right.sprite(175, 52, sp.SPIDEY, sp.SPIDEY_COLORS)
    right.rect(193, 63, 6, 6, "#e6edf3").rect(194, 64, 4, 4, "#b5192f").rect(201, 61, 5, 8, "#8250df").rect(202, 62, 3, 4, "#e6edf3")

    # Black desk, and one arm that holds both monitors.
    black, edge, steel, steel2 = "#0a0c10", "#39414f", "#8792a2", "#5d6776"
    desk = Art().rect(6, 81, 162, 6, "#1b2029").rect(4, 83, 166, 4, "#1b2029").rect(6, 81, 162, 1, "#2a313d")
    desk.rect(4, 87, 166, 4, black).rect(4, 87, 166, 1, edge).rect(8, 91, 4, 27, black).rect(162, 91, 4, 27, black)
    desk.rect(8, 91, 1, 27, edge).rect(162, 91, 1, 27, edge)
    desk.rect(134, 91, 24, 17, black).rect(135, 92, 22, 7, "#1a1e26").rect(135, 100, 22, 7, "#1a1e26")
    desk.rect(144, 95, 4, 1, steel).rect(144, 103, 4, 1, steel)
    stand = Art().rect(84, 23, 4, 60, steel).rect(87, 23, 1, 60, steel2).rect(83, 22, 6, 2, steel2).rect(79, 82, 14, 2, steel2)
    stand.rect(45, 76, 82, 3, steel).rect(45, 78, 82, 1, steel2)
    for x in (45, 124):                   # joints, and the stems up to each monitor
        stand.rect(x, 72, 3, 4, steel).rect(x - 1, 75, 5, 5, steel2).rect(x, 76, 3, 3, "#aeb8c6")
    monitors, screens, css = Art(), "", ""
    code = []
    for s in d["sources"]:
        code.append([(f'{s["repo"]}/{s["path"].split("/")[-1]}', "#f0c94d")])
        code += [highlight("".join(c if c in FONT["5x8"]["glyphs"] or c == " " else "?" for c in l)) or [] for l in s["lines"]]
        code.append([])
        code.append([])
    log = [[("$ git log --all", INK)]]
    for c in d["commits"]:
        repo = clean(c["repo"])
        lines = wrap(repo + ": " + c["message"], int((284 - LOG[2] - 4) / FONT[TYPE["log"][0]]["w"] / TYPE["log"][1]), 4)
        log.append([(lines[0][:len(repo) + 1], "#79c0ff"), (lines[0][len(repo) + 1:], "#7ee787")])
        log += [[(l, "#7ee787")] for l in lines[1:]]
        log.append([])
    for name, mx, rows, step, speed, pad in (("code", 8, code, *CODE), ("log", 89, log, *LOG)):
        monitors.rect(mx, 28, 75, 45, "#0d1117").rect(mx, 28, 75, 1, edge).rect(mx, 72, 75, 1, "#05070a")
        monitors.rect(mx + 2, 30, 71, 40, "#0b1524").rect(mx + 71, 71, 1, 1, GREEN)
        svg, rule = screen(t, name, (mx + 2) * P, 30 * P, 71 * P, 40 * P, rows, *TYPE[name], step, speed, pad)
        screens, css = screens + svg, css + rule

    # Me from behind, in the chair.
    red, red2, red3, denim = "#b5192f", "#8c1226", "#d2283f", "#33507d"
    skin, skin2 = sp.ME_COLORS["S"], sp.ME_COLORS["s"]
    things = Art().rect(66, 81, 40, 4, "#c5ccd6").rect(67, 81, 38, 1, "#eef1f5").rect(67, 83, 38, 1, "#eef1f5").rect(114, 82, 3, 3, "#eef1f5")
    things.rect(146, 78, 6, 7, "#f4ead7").rect(152, 79, 2, 1, "#f4ead7").rect(153, 80, 1, 3, "#f4ead7").rect(152, 82, 1, 1, "#f4ead7")
    things.rect(146, 80, 6, 1, red).sprite(7, 73, sp.PLANT, sp.PLANT_COLORS)

    def both(art, x, y, w, h, c):         # x counts outwards from the spine, at 86
        art.rect(86 + x, y, w, h, c).rect(86 - x - w, y, w, h, c)

    # Elbows hang level with the desk, so the forearms lie flat towards the keyboard.
    legs, forearms, body = Art(), Art(), Art()
    both(legs, 5, 104, 6, 11, denim), both(legs, 5, 104, 1, 11, "#263c60"), both(legs, 4, 114, 7, 4, "#e6edf3"), both(legs, 4, 117, 7, 1, "#8b949e")
    both(forearms, 17, 83, 6, 5, red2)
    for i, w in enumerate((14, 20, 28, 34, 38, 40)):
        body.rect(86 - w // 2, 67 + i, w, 1, red3 if i < 2 else red)
    for y in range(73, 101):              # back, narrowing to the waist
        w = 15 - (y > 79) - (y > 85)
        body.rect(86 - w, y, 2 * w, 1, red)
    for y in range(73, 89):               # upper arms, from the shoulder out to the elbow
        inner, outer = 14 + (y - 73) * 7 // 16, min(25, 20 + (y - 72) * 7 // 17)
        if y == 88:                       # round off the elbow
            outer -= 1
        both(body, inner, y, outer - inner, 1, red)
        both(body, outer - 1, y, 1, 1, red3 if y < 86 else red2)
        both(body, inner, y, 1, 1, red2)
    both(body, 21, 89, 3, 1, red2)
    body.rect(79, 68, 14, 1, red2)
    left1, left2 = (Art().rect(68, y, 5, 3, skin).rect(68, y + 2, 5, 1, skin2) for y in (81, 80))
    right1, right2 = (Art().rect(99, y, 5, 3, skin).rect(99, y + 2, 5, 1, skin2) for y in (80, 81))
    mesh, mesh2 = "#1b2028", "#2c343f"
    chair = Art().rect(74, 82, 24, 19, mesh).rect(76, 81, 20, 1, mesh2).rect(74, 82, 1, 18, mesh2).rect(97, 82, 1, 18, mesh2)
    for y in range(84, 98, 3):
        chair.rect(77, y, 18, 1, mesh2)
    chair.rect(69, 101, 34, 4, mesh2).rect(69, 101, 34, 1, "#465060").rect(70, 105, 32, 1, mesh)
    chair.rect(84, 106, 4, 13, "#465060").rect(87, 106, 1, 13, mesh2).rect(82, 118, 8, 2, mesh2).rect(72, 120, 28, 2, mesh2)
    for x in (71, 84, 97):
        chair.rect(x, 122, 4, 3, dark)
    head = Art().sprite(76, 47, sp.HEAD, sp.ME_COLORS)

    cat = Art().sprite(181, 104, sp.CAT, sp.CAT_COLORS)
    lids = Art().rect(198, 108, 1, 2, "#0b0b0f").rect(202, 108, 1, 2, "#0b0b0f")
    tail1 = Art().rect(176, 113, 6, 2, "#0b0b0f").rect(174, 109, 2, 5, "#0b0b0f").rect(173, 109, 1, 5, "#3a3f4e").rect(176, 112, 5, 1, "#3a3f4e")
    tail2 = Art().rect(176, 113, 6, 2, "#0b0b0f").rect(172, 114, 5, 2, "#0b0b0f").rect(172, 113, 9, 1, "#3a3f4e")
    steam1 = Art().rect(147, 75, 1, 2, "#c9d3de").rect(148, 73, 1, 2, "#c9d3de").rect(150, 74, 1, 2, "#c9d3de")
    steam2 = Art().rect(148, 75, 1, 2, "#c9d3de").rect(147, 73, 1, 2, "#c9d3de").rect(149, 72, 1, 2, "#c9d3de")

    svg = (
        f'<clipPath id="card"><path d="M8 0H{W-8}V4H{W-4}V8H{W}V{H-8}H{W-4}V{H-4}H{W-8}V{H}H8V{H-4}H4V{H-8}H0V8H4V4H8z"/></clipPath>'
        '<clipPath id="win"><rect x="20" y="16" width="648" height="216"/></clipPath>'
        '<g clip-path="url(#card)">' + back.svg(P)
        + '<g clip-path="url(#win)">' + sun.svg(P) + f'<g transform="translate(0 28)">{g("cloud", cloud)}</g>'
        + far.svg(P) + near.svg(P) + g("lit", lit) + g("beacon", beacon) + "</g>"
        + frame.svg(P) + right.svg(P) + stand.svg(P) + desk.svg(P) + monitors.svg(P) + screens
        + things.svg(P) + g("a2", steam1) + g("b2", steam2)
        + legs.svg(P) + forearms.svg(P) + g("a", left1) + g("b", left2) + g("a", right1) + g("b", right2) + body.svg(P)
        + chair.svg(P) + g("look", head)
        + g("a3", tail1) + g("b3", tail2) + cat.svg(P) + g("lid", lids) + "</g>"
    )
    css += (
        "@keyframes on{0%{opacity:1}50%,100%{opacity:0}}@keyframes off{0%{opacity:0}50%,100%{opacity:1}}"
        ".b,.b2,.b3,.lid{opacity:0}"
        ".a{animation:on .36s step-end infinite}.b{animation:off .36s step-end infinite}"
        ".a2{animation:on 1.4s step-end infinite}.b2{animation:off 1.4s step-end infinite}"
        ".a3{animation:on 2.6s step-end infinite}.b3{animation:off 2.6s step-end infinite}"
        ".beacon{animation:on 2s step-end infinite}.lit{animation:off 9s step-end infinite}"
        "@keyframes lid{0%,95%{opacity:0}96%,100%{opacity:1}}.lid{animation:lid 5s step-end infinite}"
        # Glance at the code, then at the commits.
        "@keyframes look{0%{transform:translateX(-4px)}45%{transform:none}50%{transform:translateX(4px)}95%,100%{transform:none}}"
        ".look{animation:look 9s step-end infinite}"
        "@keyframes cloud{from{transform:translateX(-40px)}to{transform:translateX(680px)}}"
        ".cloud{transform:translateX(300px);animation:cloud 150s steps(180) -60s infinite}"
    )
    label = "Pixel art of me from behind at a black desk with two monitors: my source code on the left, my latest commits on the right"
    return document(W, H, label, svg, t, css)


def about(d):
    t, h = Type(), 232
    b = panel(W, h) + heading(t, 28, 22, "about")
    b += t.line(28, 68, clean(d["name"]), INK, "8x16", 3)
    y = 126
    for line in [l for part in d["bio"].split("|") for l in wrap(part, 48)][:2]:
        b += t.line(28, y, line, "#d5dde6")
        y += 26
    b += t.line(28, y + 6, "now: ", MUTED) + t.line(28 + 60, y + 6, clean(d["commits"][0]["repo"]), GREEN)
    s, px, py = 6, W - 28 - 176, 28
    b += f'<path fill="{INK}" d="M{px} {py}h176v176h-176z"/><path fill="{BG}" d="M{px+4} {py+4}h168v168h-168z"/>'
    art = Art().sprite(0, 0, sp.PORTRAIT, sp.PORTRAIT_COLORS)
    b += f'<g transform="translate({px + 4} {py + 4})">{art.svg(s)}</g>'
    return document(W, h, f'About: {d["name"]}. {d["bio"]}', b, t)


def stats(d):
    t, h = Type(), 104
    b = panel(W, h)
    items = [(d["totals"]["commits"], "commits"), (d["totals"]["pull_requests"], "pull reqs"),
             (d["totals"]["contributions"], "contributions"), (f'{d["best_streak"]}d', "best streak")]
    for i, (n, label) in enumerate(items):
        x = 28 + i * 200
        b += t.line(x, 14, str(n), INK, "8x16", 3) + t.line(x, 64, label, MUTED)
    return document(W, h, ", ".join(f"{n} {l}" for n, l in items), b, t)


def title(text):
    t, h = Type(), 56
    b = panel(W, h) + heading(t, 28, 12, text)
    x = 28 + (len(text) + 4) * 16 + 12
    b += f'<path stroke="{BORDER}" stroke-width="4" stroke-dasharray="8 8" d="M{x} 28H{W - 28}"/>'
    return document(W, h, text, b, t)


def project(p):
    t, w, h = Type(), 417, 232
    c = color_of(p["language"])
    b = panel(w, h)
    # Icon: a small symmetric creature grown from the project's name.
    seed = 0
    for ch in p["name"]:
        seed = (seed * 131 + ord(ch)) % (1 << 61)
    art = Art()
    for y in range(8):
        for x in range(4):
            seed = (seed * 6364136223846793005 + 1442695040888963407) % (1 << 64)
            if (seed >> 40) % 100 < 56:
                art.rect(x, y, 1, 1, c).rect(7 - x, y, 1, 1, c)
    b += f'<path fill="{c}" opacity=".18" d="M24 24h64v64h-64z"/><g transform="translate(32 32)">{art.svg(6)}</g>'
    b += t.line(104, 24, clean(p["name"]), INK, "8x16", 2)
    b += f'<path fill="{c}" d="M104 68h12v12h-12z"/>' + t.line(124, 62, clean(p["language"]), MUTED)
    y = 106
    for line in wrap(p["description"], 30, 4):
        b += t.line(24, y, line, "#d5dde6")
        y += 26
    if p["stars"]:
        s = f'{p["stars"]} stars' if p["stars"] > 1 else "1 star"
        b += t.line(w - 24 - t.width(s), 62, s, GREEN)
    # 8 spare pixels below, so the cards keep apart when a phone stacks them.
    return document(w, h + 8, f'{p["name"]}: {p["description"]} ({p["language"]})', b, t)


def activity(d):
    t, h, weeks, cell, gap = Type(), 280, 18, 22, 4
    b = panel(W, h) + heading(t, 28, 22, "activity")
    level = {k: v for k, v in d["calendar"]}
    last = date.fromisoformat(d["as_of"])
    start = last - timedelta(days=(last.weekday() + 1) % 7 + 7 * (weeks - 1))
    for i in range(weeks * 7):
        day = start + timedelta(days=i)
        if day > last:
            break
        x, y = 28 + i // 7 * (cell + gap), 72 + i % 7 * (cell + gap)
        cls = ' class="cur"' if day == last else ""
        n = level.get(day.isoformat(), 0)
        b += f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{HEAT[n]}"/>'
        if cls:                           # today's square blinks like a cursor
            b += f'<path{cls} fill="{INK}" d="M{x-2} {y-2}h26v26h-26zM{x} {y}v22h22v-22z"/>'
    for i, (label, n) in enumerate((("current streak", d["current_streak"]), ("best streak", d["best_streak"]))):
        y = 72 + i * 92
        b += t.line(540, y, label, MUTED) + t.line(540, y + 28, f'{n} day{"" if n == 1 else "s"}', INK, "8x16", 3)
    return document(W, h, f'Activity: current streak {d["current_streak"]} days, best streak {d["best_streak"]} days', b, t)


def main():
    d = json.loads((ROOT / "data" / "profile.json").read_text())
    out = {"room": room(d), "about": about(d), "stats": stats(d), "projects": title("projects"), "activity": activity(d)}
    for p in d["projects"]:
        out["project-" + p["name"].lower()] = project(p)
    for name, svg in out.items():
        (ROOT / "assets" / f"{name}.svg").write_text(svg)
        print(f"{name}.svg {len(svg) / 1024:.1f} KB")


if __name__ == "__main__":
    main()
