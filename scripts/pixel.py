"""Tiny pixel-art toolkit: a pixel canvas and a bitmap font, both written as SVG paths.

GitHub shows README images without scripts or web fonts, so every letter here is
drawn from pixels and every animation is plain CSS inside the SVG.
"""
import json
import textwrap
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT = json.loads((ROOT / "data" / "font.json").read_text())

BG, BORDER, INK, MUTED, GREEN = "#151b23", "#2b3440", "#f0f6fc", "#9aa4b0", "#3fb950"


class Art:
    """A sparse pixel canvas that comes out as one path per colour."""

    def __init__(self):
        self.px = {}

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.px[xx, yy] = color
        return self

    def sprite(self, x, y, rows, colors):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".":
                    self.px[x + i, y + j] = colors[ch]
        return self

    def svg(self, scale):
        # Join pixels into horizontal runs, then stack equal runs into taller boxes.
        runs, by_color = {}, {}
        for (x, y) in sorted(self.px, key=lambda p: (p[1], p[0])):
            c = self.px[x, y]
            if self.px.get((x - 1, y)) == c:
                continue
            w = 1
            while self.px.get((x + w, y)) == c:
                w += 1
            above = runs.pop((x, y, w, c), None)
            box = above or [x, y, w, 0]
            box[3] += 1
            runs[x, y + 1, w, c] = box
            if above is None:
                by_color.setdefault(c, []).append(box)
        s = scale
        return "".join(
            f'<path fill="{c}" d="'
            + "".join(f"M{x*s} {y*s}h{w*s}v{h*s}h-{w*s}z" for x, y, w, h in boxes)
            + '"/>'
            for c, boxes in by_color.items()
        )


class Type:
    """Sets text in the bitmap font. Glyphs are defined once and reused."""

    def __init__(self):
        self.used = {}

    def width(self, text, font="6x12", scale=2):
        return len(text) * FONT[font]["w"] * scale

    def line(self, x, y, text, color=INK, font="6x12", scale=2, cls=""):
        """Draw text with its top-left corner at x, y."""
        f, out = FONT[font], []
        for i, ch in enumerate(text):
            if ch == " ":
                continue
            if ch not in f["glyphs"]:
                ch = "?"
            gid = f"{'abc'[list(FONT).index(font)]}{ord(ch):x}"
            self.used[gid] = (font, ch)
            out.append(f'<use href="#{gid}" x="{i * f["w"]}"/>')
        c = f' class="{cls}"' if cls else ""
        return f'<g{c} fill="{color}" transform="translate({x} {y}) scale({scale})">{"".join(out)}</g>'

    def defs(self):
        out = []
        for gid, (font, ch) in sorted(self.used.items()):
            w, h = FONT[font]["w"], FONT[font]["h"]
            bits, art = FONT[font]["glyphs"][ch], Art()
            per = len(bits) // h
            for y in range(h):
                row = int(bits[y * per:(y + 1) * per], 16)
                for x in range(w):
                    if row >> (per * 4 - 1 - x) & 1:
                        art.px[x, y] = ""
            out.append(art.svg(1).replace('<path fill=""', f'<path id="{gid}"'))
        return "<defs>" + "".join(out) + "</defs>"


CURSOR_CSS = "@keyframes blink{0%,55%{opacity:1}56%,100%{opacity:0}}.cur{animation:blink 1.1s step-end infinite}"
STILL_CSS = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def heading(t, x, y, text, scale=2):
    """'> TITLE_' with a flickering underscore cursor."""
    title = f"> {text.upper()}"
    w = 8 * scale
    cx = x + len(title) * w + scale
    return t.line(x, y, title, GREEN, "8x16", scale) + (
        f'<rect class="cur" x="{cx}" y="{y + 12 * scale}" width="{w - scale}" height="{2 * scale}" fill="{GREEN}"/>'
    )


def panel(w, h):
    """Card background with stepped pixel corners."""
    def shape(o, c):
        a, b = o + 4, o + 8
        return (f'<path fill="{c}" d="M{b} {o}H{w-b}V{a}H{w-a}V{b}H{w-o}V{h-b}H{w-a}V{h-a}H{w-b}V{h-o}'
                f'H{b}V{h-a}H{a}V{h-b}H{o}V{b}H{a}V{a}H{b}z"/>')
    return shape(0, BORDER) + shape(2, BG)


def document(w, h, label, body, t, css=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" shape-rendering="crispEdges"><title>{escape(label)}</title>'
        f"<style>{css}{CURSOR_CSS}{STILL_CSS}</style>{t.defs()}{body}</svg>\n"
    )


def clean(text):
    """Commit messages and descriptions can hold characters that the font lacks."""
    for a, b in {"\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"', "\u2013": "-",
                 "\u2014": "-", "\u2026": "...", "\u2192": "->"}.items():
        text = text.replace(a, b)
    return " ".join("".join(c for c in text if c in FONT["6x12"]["glyphs"] or c.isspace()).split())


def wrap(text, chars, lines=99):
    out = textwrap.wrap(clean(text), chars)
    if len(out) > lines:
        out = out[:lines]
        out[-1] = out[-1][: chars - 3].rstrip() + "..."
    return out
