"""Briques communes des visuels : jetons, polices embarquées, cartes SVG."""

import base64
import functools
import io
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "design" / "fonts"
OUT = ROOT / "assets"

THEMES = {
    "light": {"bg": "#F7F6F2", "ink": "#121212", "muted": "#6E6D68", "rule": "#DEDCD5",
              "accent": "#FF4D00", "cells": ["#ECEAE4", "#FFD3BF", "#FFA67F", "#FF7840", "#FF4D00"]},
    "dark": {"bg": "#141413", "ink": "#F2F1EC", "muted": "#8C8B85", "rule": "#2C2C29",
             "accent": "#FF5A1F", "cells": ["#22221F", "#4A2414", "#7A3517", "#B8461A", "#FF5A1F"]},
}

# Largeurs : la grande variante sert l'ordinateur, l'étroite le téléphone.
WIDE, NARROW = 1200, 720

FACES = {
    "Serif": ("instrument-serif-latin-400-normal.woff2", "normal", 400),
    "SerifI": ("instrument-serif-latin-400-italic.woff2", "italic", 400),
    "Sans": ("inter-latin-400-normal.woff2", "normal", 400),
    "SansM": ("inter-latin-500-normal.woff2", "normal", 500),
    "Mono": ("jetbrains-mono-latin-400-normal.woff2", "normal", 400),
}


@functools.lru_cache(maxsize=None)
def _face(name: str, text: str) -> str:
    file, style, weight = FACES[name]
    font = TTFont(FONTS / file)
    opts = subset.Options()
    opts.flavor = "woff2"
    sub = subset.Subsetter(opts)
    sub.populate(text=text + " .")
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    fam = "Serif" if name.startswith("Serif") else ("Sans" if name.startswith("Sans") else "Mono")
    return f"@font-face{{font-family:{fam};font-style:{style};font-weight:{weight};src:url(data:font/woff2;base64,{data}) format('woff2')}}"


class Canvas:
    """Petit carnet de dessin : on y pose du texte et des formes, il rend le SVG."""

    def __init__(self, w, h, theme, card=True):
        self.w, self.h, self.t, self.card = w, h, theme, card
        self.parts, self.used = [], {k: set() for k in FACES}

    def text(self, x, y, s, face="Sans", size=20, fill="ink", anchor="start", track=0):
        self.used[face].update(s)
        fam = {"Serif": "Serif", "SerifI": "Serif", "Sans": "Sans", "SansM": "Sans", "Mono": "Mono"}[face]
        style = ' font-style="italic"' if face == "SerifI" else ""
        weight = ' font-weight="500"' if face == "SansM" else ""
        ls = f' letter-spacing="{track}"' if track else (' letter-spacing=".08em"' if face == "Mono" else "")
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="{fam}" font-size="{size}"{style}{weight}{ls} '
            f'fill="{self.t.get(fill, fill)}" text-anchor="{anchor}">{escape(s)}</text>')

    def rich(self, x, y, runs, size, track=0):
        """Une ligne en plusieurs morceaux : [(texte, face, couleur), ...]."""
        spans = []
        for s, face, fill in runs:
            self.used[face].update(s)
            it = ' font-style="italic"' if face == "SerifI" else ""
            spans.append(f'<tspan{it} fill="{self.t.get(fill, fill)}">{escape(s)}</tspan>')
        self.parts.append(f'<text x="{x}" y="{y}" font-family="Serif" font-size="{size}" letter-spacing="{track}">{"".join(spans)}</text>')

    def line(self, x1, y1, x2, y2):
        self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{self.t["rule"]}" stroke-width="1.5"/>')

    def dot(self, cx, cy, r=6, fill="accent"):
        self.parts.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{self.t.get(fill, fill)}"/>')

    def rect(self, x, y, w, h, fill, rx=0):
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{self.t.get(fill, fill)}"/>')

    def paragraph(self, x, y, s, width, size=22, lh=1.45, face="Sans", fill="ink"):
        """Texte renvoyé à la ligne (largeur estimée) ; rend la position sous le dernier trait."""
        per = int(width / (size * 0.53))
        lines, cur = [], ""
        for word in s.split():
            if len(cur) + len(word) + 1 > per and cur:
                lines.append(cur)
                cur = word
            else:
                cur = f"{cur} {word}".strip()
        if cur:
            lines.append(cur)
        for i, l in enumerate(lines):
            self.text(x, y + i * size * lh, l, face, size, fill)
        return y + (len(lines) - 1) * size * lh

    def render(self) -> str:
        faces = "".join(_face(k, "".join(sorted(v))) for k, v in self.used.items() if v)
        bg = f'<rect width="{self.w}" height="{self.h}" rx="20" fill="{self.t["bg"]}"/>' if self.card else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}" role="img"><style>{faces}</style>{bg}{"".join(self.parts)}</svg>\n')


def write_all(slug, draw):
    """draw(theme, narrow) -> Canvas ; écrit les 4 variantes."""
    OUT.mkdir(exist_ok=True)
    for mode, theme in THEMES.items():
        for narrow in (False, True):
            path = OUT / f"{slug}-{mode}-{'narrow' if narrow else 'wide'}.svg"
            path.write_text(draw(theme, narrow).render(), encoding="utf-8")
