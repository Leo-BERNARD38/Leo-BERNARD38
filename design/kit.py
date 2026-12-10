"""Briques communes des visuels : polices embarquées, mesure du texte, rendu SVG.

Deux familles de visuels :
- la DA globale du profil (hero, intertitres, parcours, outils, chiffres) : Archivo, filets fins,
  chiffres très grands, un seul orange en aplat, fond transparent posé sur celui de GitHub ;
- les cartes projet : chacune reprend la DA de son projet (police, couleurs, rayon).
"""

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
WIDE, NARROW = 1200, 720

FILES = {
    ("Archivo", 500): "archivo-latin-500-normal", ("Archivo", 600): "archivo-latin-600-normal",
    ("Host Grotesk", 500): "host-grotesk-latin-500-normal", ("Host Grotesk", 600): "host-grotesk-latin-600-normal",
    ("Inter Tight", 500): "inter-tight-latin-500-normal", ("Inter Tight", 600): "inter-tight-latin-600-normal",
    ("Bagel Fat One", 400): "bagel-fat-one-latin-400-normal",
    ("Figtree", 500): "figtree-latin-500-normal", ("Figtree", 600): "figtree-latin-600-normal",
    ("Barlow", 500): "barlow-latin-500-normal", ("Barlow Condensed", 600): "barlow-condensed-latin-600-normal",
    ("IBM Plex Sans", 500): "ibm-plex-sans-latin-500-normal", ("IBM Plex Sans", 600): "ibm-plex-sans-latin-600-normal",
    ("Inter", 500): "inter-latin-500-normal", ("Inter", 600): "inter-latin-600-normal",
}


@functools.lru_cache(maxsize=None)
def _font(key):
    return TTFont(FONTS / f"{FILES[key]}.woff2")


def measure(s, size, key, track=0.0):
    f = _font(key)
    cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
    adv = sum(hmtx[cmap.get(ord(ch), cmap[32])][0] for ch in s)
    return adv / upm * size + track * size * max(len(s) - 1, 0)


@functools.lru_cache(maxsize=None)
def _face(key, text):
    font = TTFont(FONTS / f"{FILES[key]}.woff2")
    opts = subset.Options()
    opts.flavor = "woff2"
    sub = subset.Subsetter(opts)
    sub.populate(text=text + " .")
    sub.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    fam, weight = key
    return f"@font-face{{font-family:'{fam}';font-weight:{weight};src:url(data:font/woff2;base64,{data}) format('woff2')}}"


class Type:
    """Un style de texte : police, graisse, interlettrage (em), capitales."""

    def __init__(self, family, weight, track=0.0, caps=False):
        self.key, self.track, self.caps = (family, weight), track, caps

    def fmt(self, s):
        return s.upper() if self.caps else s


class Canvas:
    def __init__(self, w, h, colors, bg=None, radius=0):
        self.w, self.h, self.c, self.bg, self.radius = w, h, colors, bg, radius
        self.parts, self.used = [], {}

    def col(self, k):
        return self.c.get(k, k)

    def text(self, x, y, s, size, ty, fill="ink", anchor="start"):
        s = ty.fmt(s)
        self.used.setdefault(ty.key, set()).update(s)
        fam, weight = ty.key
        self.parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="\'{fam}\',Helvetica,Arial,sans-serif" font-size="{size}" '
            f'font-weight="{weight}" letter-spacing="{ty.track}em" fill="{self.col(fill)}" text-anchor="{anchor}">{escape(s)}</text>')
        return measure(s, size, ty.key, ty.track)

    def width(self, s, size, ty):
        return measure(ty.fmt(s), size, ty.key, ty.track)

    def line(self, x1, y1, x2, y2, color="rule"):
        self.parts.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{self.col(color)}" stroke-width="1"/>')

    def rect(self, x, y, w, h, fill, rx=0):
        self.parts.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{max(w, 0):.1f}" height="{h:.1f}" rx="{rx}" fill="{self.col(fill)}"/>')

    def plaque(self, x, y_base, s, size, ty, fill="accent", on="on_accent", rx=4, anchor="start"):
        """Aplat de couleur, texte dessus. Rend sa largeur."""
        w = self.width(s, size, ty)
        pad_x, h = size * 0.6, size * 1.65
        if anchor == "end":
            x -= w + 2 * pad_x
        self.rect(x, y_base - size * 1.12, w + 2 * pad_x, h, fill, rx=rx)
        self.text(x + pad_x, y_base, s, size, ty, on)
        return w + 2 * pad_x

    def wrap(self, s, size, width, ty):
        lines, cur = [], ""
        for word in s.split():
            test = f"{cur} {word}".strip()
            if cur and self.width(test, size, ty) > width:
                lines.append(cur)
                cur = word
            else:
                cur = test
        return lines + ([cur] if cur else [])

    def paragraph(self, x, y, s, width, size, ty, lh=1.45, fill="ink"):
        lines = self.wrap(s, size, width, ty)
        for i, l in enumerate(lines):
            self.text(x, y + i * size * lh, l, size, ty, fill)
        return y + (len(lines) - 1) * size * lh

    def render(self):
        faces = "".join(_face(k, "".join(sorted(u))) for k, u in self.used.items() if u)
        bg = f'<rect width="{self.w}" height="{int(self.h)}" rx="{self.radius}" fill="{self.col(self.bg)}"/>' if self.bg else ""
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{int(self.h)}" '
                f'viewBox="0 0 {self.w} {int(self.h)}" role="img"><style>{faces}</style>{bg}{"".join(self.parts)}</svg>\n')


def write_all(slug, draw, themes):
    """draw(colors, narrow) -> Canvas ; themes = {'light': {...}, 'dark': {...}}."""
    OUT.mkdir(exist_ok=True)
    for mode, colors in themes.items():
        for narrow in (False, True):
            (OUT / f"{slug}-{mode}-{'narrow' if narrow else 'wide'}.svg").write_text(
                draw(colors, narrow).render(), encoding="utf-8")


# ── DA globale du profil ────────────────────────────────────────────────
GLOBAL = {
    # Posée sur GitHub : fond #ffffff en clair, #0d1117 en sombre.
    "light": {"ink": "#191613", "muted": "#6B645A", "rule": "#E4DED3", "accent": "#FF3200", "on_accent": "#FFFFFF",
              "cells": ["#EFEBE4", "#FFD0BF", "#FF9F7A", "#FF6A3A", "#FF3200"],
              "bars": ["#191613", "#5E564C", "#8F877A", "#BDB6AA", "#E4DED3"]},
    "dark": {"ink": "#EFEAE1", "muted": "#9A9389", "rule": "#262A31", "accent": "#FF3200", "on_accent": "#FFFFFF",
             "cells": ["#171B22", "#4A1C0E", "#7A2810", "#B83411", "#FF3200"],
             "bars": ["#EFEAE1", "#B5AEA3", "#857E74", "#57514A", "#262A31"]},
}
G_DISPLAY = Type("Archivo", 600, -0.035)
G_TITLE = Type("Archivo", 600, -0.02)
G_BODY = Type("Archivo", 500, -0.005)
G_LABEL = Type("Archivo", 600, 0.07, caps=True)
