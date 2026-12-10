"""Génère les visuels fixes du README (assets/*.svg).

    pip install fonttools brotli
    python design/build.py

Chaque visuel existe en 4 variantes : clair / sombre × large (ordinateur) / étroit (téléphone).
La carte des chiffres est générée chaque jour par design/stats.py.
"""

from kit import (G_BODY, G_DISPLAY, G_LABEL, G_TITLE, GLOBAL, NARROW, WIDE, Canvas, Type,
                 write_all)

# ── Les DA des projets (reprises de leurs dépôts) ───────────────────────
BRANDS = {
    # ModNation V2 : Host Grotesk, orange de marque #ff3200 en aplat, texte blanc dessus.
    "modnation": dict(
        title=Type("Host Grotesk", 600, -0.03), body=Type("Host Grotesk", 500, -0.005),
        label=Type("Host Grotesk", 600, 0.04, caps=True), radius=14,
        light={"bg": "#F6F3F1", "ink": "#1D1A19", "muted": "#58524F", "rule": "#E3DDDA", "accent": "#FF3200", "on_accent": "#FFFFFF"},
        dark={"bg": "#191919", "ink": "#F5F5F5", "muted": "#AAAAAA", "rule": "#2E2E2E", "accent": "#FF3200", "on_accent": "#FFFFFF"}),
    # Fondeurs : Inter Tight 600 serré, orange en aplat avec texte encre, marbre clair / encre.
    "fondeurs": dict(
        title=Type("Inter Tight", 600, -0.045), body=Type("Inter Tight", 500, -0.005),
        label=Type("Inter Tight", 600, 0.05, caps=True), radius=24,
        light={"bg": "#F3F3F1", "ink": "#0E0E10", "muted": "#5E5E66", "rule": "#E4E4E0", "accent": "#FF5B14", "on_accent": "#0E0E10"},
        dark={"bg": "#0E0E10", "ink": "#F3F3F1", "muted": "#9A9AA2", "rule": "#26262B", "accent": "#FF5B14", "on_accent": "#0E0E10"}),
    # Kizamène : Bagel Fat One pour le titre, Figtree pour le texte, violet = l'action.
    "kizamene": dict(
        title=Type("Bagel Fat One", 400, -0.01), body=Type("Figtree", 500, 0),
        label=Type("Figtree", 600, 0.04, caps=True), radius=24,
        light={"bg": "#F4F4F6", "ink": "#17161B", "muted": "#6B6975", "rule": "#E2E2E8", "accent": "#7A52E0", "on_accent": "#FFFFFF"},
        dark={"bg": "#141318", "ink": "#F4F4F6", "muted": "#A19FAB", "rule": "#3B3944", "accent": "#7A52E0", "on_accent": "#FFFFFF"}),
    # Enroule : Barlow Condensed en capitales, Barlow, un seul jaune en plaque (coins de panneau, 6 px).
    "enroule": dict(
        title=Type("Barlow Condensed", 600, 0.005, caps=True), body=Type("Barlow", 500, 0),
        label=Type("Barlow Condensed", 600, 0.03, caps=True), radius=16, plaque_rx=6,
        light={"bg": "#EDEDEA", "ink": "#101214", "muted": "#5B6067", "rule": "#CFD0CE", "accent": "#FFD21F", "on_accent": "#101214"},
        dark={"bg": "#101214", "ink": "#ECEAE4", "muted": "#9BA1AA", "rule": "#2A2D32", "accent": "#FFD21F", "on_accent": "#101214"}),
    # Basalte : le panel (Inter, neutres francs, bleu d'action).
    "basalte": dict(
        title=Type("Inter", 600, -0.03), body=Type("Inter", 500, -0.01),
        label=Type("Inter", 600, 0.04, caps=True), radius=10,
        light={"bg": "#FAFAFA", "ink": "#171717", "muted": "#666666", "rule": "#E5E5E5", "accent": "#0B6AE3", "on_accent": "#FFFFFF"},
        dark={"bg": "#0A0A0A", "ink": "#EDEDED", "muted": "#A1A1A1", "rule": "#262626", "accent": "#0B6AE3", "on_accent": "#FFFFFF"}),
    # Stint : IBM Plex Sans, papier chaud, bleu pétrole.
    "stint": dict(
        title=Type("IBM Plex Sans", 600, -0.02), body=Type("IBM Plex Sans", 500, 0),
        label=Type("IBM Plex Sans", 600, 0.05, caps=True), radius=12,
        light={"bg": "#F1F0EC", "ink": "#16191C", "muted": "#4B5157", "rule": "#DCDAD4", "accent": "#1E5273", "on_accent": "#FFFFFF"},
        dark={"bg": "#121212", "ink": "#EFEDE8", "muted": "#B0ADA6", "rule": "#2D2D2B", "accent": "#74B6D9", "on_accent": "#06121C"}),
}
# claude-mods n'a pas de DA propre : il prend celle du profil, en carte.
BRANDS["claude-mods"] = dict(
    title=G_DISPLAY, body=G_BODY, label=G_LABEL, radius=16,
    light={"bg": "#F5F2EC", **{k: v for k, v in GLOBAL["light"].items() if k in ("ink", "muted", "rule", "accent", "on_accent")}},
    dark={"bg": "#161A21", **{k: v for k, v in GLOBAL["dark"].items() if k in ("ink", "muted", "rule", "accent", "on_accent")}})

# ── Contenu ─────────────────────────────────────────────────────────────
PROJECTS = [
    ("modnation", "ModNation", "modnation.fr", "V2 en cours",
     "Plateforme communautaire de la préparation automobile : builds, catalogue de pièces et de véhicules. La V2, une réécriture complète, est en cours.",
     ["TypeScript", "PostgreSQL", "WebGL"]),
    ("fondeurs", "Fondeurs", "fondeurs.fr", "En ligne",
     "Tenir sa semaine de sport entre potes. Chacun fixe son objectif, on s'encourage, et chaque séance taille un peu plus sa statue de marbre.",
     ["TypeScript", "MariaDB", "PWA"]),
    ("kizamene", "Kizamène", "kizamene.fr", "En ligne",
     "Organiser les sorties entre amis, « qui amène quoi » : disponibilités, covoiturage, budget, logistique, souvenirs. 38 écrans, 9 modules.",
     ["React 19", "Fastify", "MariaDB", "PWA"]),
    ("enroule", "Enroule", "", "v1 en construction",
     "Concevoir une balade moto à plusieurs, en temps réel, sur les plus belles routes notées. Chacun la suit ensuite avec son propre GPS.",
     ["Astro", "Hono", "PostGIS", "Python"]),
    ("basalte", "Basalte", "github.com/Leo-BERNARD38/basalte", "Open source",
     "Un socle pour des landing pages que leurs propriétaires modifient eux-mêmes : site statique, panel d'édition, installé comme un package npm.",
     ["TypeScript", "Astro"]),
    ("stint", "Stint", "leo-bernard38.github.io/Stint", "En ligne",
     "Chronométrer ses tâches de dev et de support, puis reporter le temps dans Jira. Sans build, et hors-ligne.",
     ["JavaScript", "ES modules"]),
    ("claude-mods", "claude-mods", "github.com/Leo-BERNARD38/claude-mods", "Open source",
     "Plugins Claude Code : un bandeau des limites d'usage, et un garde-fou qui règle le rythme des agents pour tenir la semaine.",
     ["TypeScript", "Claude Code"]),
]

PARCOURS = [
    ("PERFMANAGER", "Développeur full-stack", "Angular · Symfony · Nuxt · SQL"),
    ("GreenWITS", "Développeur full-stack & designer", "React · Python · MongoDB"),
    ("CampingCarPartner.fr", "Développeur web & designer", "PHP · jQuery · MySQL"),
    ("Master Informatique", "Création & intégration multimédia", "Diplôme"),
]

OUTILS = [
    ("Front", "TypeScript, React, Angular, Nuxt, Astro, Vite"),
    ("Back", "Node (Fastify, Hono), Symfony, Laravel, Python"),
    ("Données", "PostgreSQL / PostGIS, MariaDB, MySQL, MongoDB"),
    ("Design", "Figma, design systems, prototypage"),
    ("Au quotidien", "Git, GitHub Actions, Playwright, Claude Code"),
]

SECTIONS = {
    "projets": ("01", "Projets", "Chacun dans sa propre DA"),
    "parcours": ("02", "Parcours", "Où j'ai appris le métier"),
    "outils": ("03", "Outils", "Ce que j'utilise au quotidien"),
    "chiffres": ("04", "Chiffres", "Dépôts publics et privés, chaque jour"),
}


# ── DA globale ──────────────────────────────────────────────────────────
def hero(c_, narrow):
    if not narrow:
        w = WIDE
        c = Canvas(w, 470, c_)
        c.text(0, 40, "Léo Bernard", 16, G_LABEL, "muted")
        c.text(w, 40, "Développeur full-stack · Designer UX/UI", 16, G_LABEL, "muted", anchor="end")
        c.line(0, 68, w, 68)
        size = 104
        c.text(-4, 190, "Je conçois, je code,", size, G_DISPLAY)
        x = c.text(-4, 305, "je mets ", size, G_DISPLAY)
        tw = c.width("en ligne.", size, G_DISPLAY)
        c.rect(x - 4 + 6, 305 - size * 0.78, tw + 24, size * 0.98, "accent", rx=6)
        c.text(x - 4 + 18, 305, "en ligne.", size, G_DISPLAY, "on_accent")
        c.line(0, 372, w, 372)
        col = w / 3
        for i, (k, v) in enumerate([("Aujourd'hui", "Full-stack chez PERFMANAGER"), ("Formation", "Master Informatique"), ("Basé en", "France")]):
            c.text(i * col, 412, k, 14, G_LABEL, "muted")
            c.text(i * col, 444, v, 21, G_BODY)
    else:
        w = NARROW
        c = Canvas(w, 860, c_)
        c.text(0, 44, "Léo Bernard", 22, G_LABEL, "muted")
        c.line(0, 78, w, 78)
        size = 104
        for i, s in enumerate(["Je conçois,", "je code,", "je mets"]):
            c.text(-4, 200 + i * 108, s, size, G_DISPLAY)
        tw = c.width("en ligne.", size, G_DISPLAY)
        y = 200 + 3 * 108
        c.rect(-2, y - size * 0.78, tw + 24, size * 0.98, "accent", rx=8)
        c.text(10, y, "en ligne.", size, G_DISPLAY, "on_accent")
        c.text(0, 600, "Développeur full-stack · Designer UX/UI", 21, G_LABEL, "muted")
        c.line(0, 640, w, 640)
        for i, (k, v) in enumerate([("Aujourd'hui", "Full-stack, PERFMANAGER"), ("Formation", "Master Informatique"), ("Basé en", "France")]):
            y = 694 + i * 60
            c.text(0, y, k, 18, G_LABEL, "muted")
            c.text(w, y, v, 26, G_BODY, anchor="end")
    return c


def section(num, title, sub):
    def draw(c_, narrow):
        if not narrow:
            c = Canvas(WIDE, 150, c_)
            c.line(0, 24, WIDE, 24)
            c.plaque(0, 108, num, 18, G_LABEL, rx=4)
            c.text(70, 116, title, 60, G_DISPLAY)
            c.text(WIDE, 112, sub, 15, G_LABEL, "muted", anchor="end")
        else:
            c = Canvas(NARROW, 230, c_)
            c.line(0, 24, NARROW, 24)
            c.plaque(0, 96, num, 22, G_LABEL, rx=5)
            c.text(-3, 178, title, 80, G_DISPLAY)
            c.text(0, 218, sub, 18, G_LABEL, "muted")
        return c
    return draw


def parcours(c_, narrow):
    if not narrow:
        row = 84
        c = Canvas(WIDE, row * len(PARCOURS) + 4, c_)
        for i, (org, role, stack) in enumerate(PARCOURS):
            y = i * row
            if i:
                c.line(0, y, WIDE, y)
            c.text(0, y + 54, org, 34, G_TITLE)
            c.text(470, y + 50, role, 20, G_BODY)
            c.text(WIDE, y + 50, stack, 14, G_LABEL, "muted", anchor="end")
    else:
        row = 168
        c = Canvas(NARROW, row * len(PARCOURS), c_)
        for i, (org, role, stack) in enumerate(PARCOURS):
            y = i * row
            if i:
                c.line(0, y, NARROW, y)
            c.text(0, y + 62, org, 46, G_TITLE)
            c.text(0, y + 104, role, 26, G_BODY)
            c.text(0, y + 140, stack, 18, G_LABEL, "muted")
    return c


def outils(c_, narrow):
    if not narrow:
        row = 62
        c = Canvas(WIDE, row * len(OUTILS) + 4, c_)
        for i, (k, v) in enumerate(OUTILS):
            y = i * row
            if i:
                c.line(0, y, WIDE, y)
            c.text(0, y + 39, k, 15, G_LABEL, "muted")
            c.text(260, y + 40, v, 22, G_BODY)
    else:
        c = Canvas(NARROW, 10, c_)
        y = 0
        for i, (k, v) in enumerate(OUTILS):
            if i:
                c.line(0, y, NARROW, y)
            c.text(0, y + 46, k, 18, G_LABEL, "muted")
            end = c.paragraph(0, y + 88, v, NARROW, 27, G_BODY, lh=1.35)
            y = end + 34
        c.h = y
    return c


# ── Cartes projet ───────────────────────────────────────────────────────
def project(i, slug, name, domain, state, desc, stack):
    b = BRANDS[slug]
    title, body, label = b["title"], b["body"], b["label"]
    rx_pl = b.get("plaque_rx", 5)
    stack_s = " · ".join(stack)
    num = f"{i:02d}"

    def draw(c_, narrow):
        if not narrow:
            w, p = WIDE, 52
            c = Canvas(w, 10, c_, bg="bg", radius=b["radius"])
            c.text(p, 62, num, 16, label, "muted")
            c.plaque(w - p, 64, state, 15, label, rx=rx_pl, anchor="end")
            c.text(p - 3, 148, name, 70, title)
            end = c.paragraph(p, 198, desc, 860, 21, body, lh=1.45, fill="muted")
            y = end + 42
            c.line(p, y, w - p, y)
            c.text(p, y + 38, stack_s, 14, label, "muted")
            if domain:
                c.text(w - p, y + 38, domain, 17, body, anchor="end")
            c.h = y + 66
        else:
            w, p = NARROW, 40
            c = Canvas(w, 10, c_, bg="bg", radius=b["radius"] * 1.3)
            c.text(p, 70, num, 20, label, "muted")
            c.plaque(w - p, 72, state, 19, label, rx=rx_pl, anchor="end")
            c.text(p - 3, 178, name, 86, title)
            end = c.paragraph(p, 242, desc, w - 2 * p, 28, body, lh=1.42, fill="muted")
            y = end + 48
            c.line(p, y, w - p, y)
            c.text(p, y + 46, stack_s, 18, label, "muted")
            if domain:
                c.text(p, y + 88, domain, 23, body)
                y += 42
            c.h = y + 82
        return c
    return draw


def main():
    write_all("hero", hero, GLOBAL)
    for slug, args in SECTIONS.items():
        write_all(slug, section(*args), GLOBAL)
    for i, (slug, *rest) in enumerate(PROJECTS, 1):
        b = BRANDS[slug]
        write_all(f"projet-{slug}", project(i, slug, *rest), {"light": b["light"], "dark": b["dark"]})
    write_all("carte-parcours", parcours, GLOBAL)
    write_all("carte-outils", outils, GLOBAL)
    print("ok")


if __name__ == "__main__":
    main()
