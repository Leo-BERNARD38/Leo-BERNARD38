"""Génère les visuels fixes du README (assets/*.svg).

    pip install fonttools brotli
    python design/build.py

Chaque visuel existe en 4 variantes : clair / sombre × large (ordinateur) / étroit (téléphone).
La carte des chiffres, elle, est générée chaque jour par design/stats.py.
"""

from kit import NARROW, WIDE, Canvas, write_all

# ── Contenu ─────────────────────────────────────────────────────────────
PROJECTS = [
    ("modnation", "ModNation", "modnation.fr", "En ligne",
     "Plateforme communautaire de la préparation automobile : builds, catalogue de pièces et de véhicules. La V2, une réécriture complète, est en cours.",
     ["TypeScript", "PostgreSQL", "WebGL"]),
    ("fondeurs", "Fondeurs", "fondeurs.fr", "En ligne",
     "Tenir sa semaine de sport entre potes. Chacun fixe son objectif, on s'encourage, et chaque séance taille un peu plus sa statue de marbre.",
     ["TypeScript", "MariaDB", "PWA"]),
    ("kizamene", "Kizamène", "", "Livré",
     "Organiser les sorties entre amis, « qui amène quoi » : disponibilités, covoiturage, budget, logistique, souvenirs. 38 écrans, 9 modules.",
     ["React 19", "Fastify", "MariaDB", "PWA"]),
    ("enroule", "Enroule", "enroule.fr", "v1 en construction",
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
    ("FRONT", "TypeScript, React, Angular, Nuxt, Astro, Vite"),
    ("BACK", "Node (Fastify, Hono), Symfony, Laravel, Python"),
    ("DONNÉES", "PostgreSQL / PostGIS, MariaDB, MySQL, MongoDB"),
    ("DESIGN", "Figma, design systems, prototypage"),
    ("AU QUOTIDIEN", "Git, GitHub Actions, Playwright, Claude Code"),
]

SECTIONS = {
    "projets": ("01", "Projets", "Ce que je construis en ce moment"),
    "parcours": ("02", "Parcours", "Où j'ai appris le métier"),
    "outils": ("03", "Outils", "Ce que j'utilise au quotidien"),
    "chiffres": ("04", "Chiffres", "Dépôts publics et privés, mis à jour chaque jour"),
}

META = [("AUJOURD'HUI", "Full-stack chez PERFMANAGER"), ("FORMATION", "Master Informatique"), ("BASÉ EN", "France")]


def mono_w(s, size):
    return len(s) * size * 0.68


def status(c, x_right, y, label, size):
    label = label.upper()
    c.text(x_right, y, label, "Mono", size, "muted", anchor="end")
    c.dot(x_right - mono_w(label, size) - 12, y - size * 0.36, r=size * 0.33)


# ── Visuels ─────────────────────────────────────────────────────────────
def hero(t, narrow):
    if not narrow:
        w, p = WIDE, 64
        c = Canvas(w, 520, t)
        c.dot(p + 6, 74)
        c.text(p + 24, 80, "LÉO BERNARD", "Mono", 15, "muted")
        c.text(w - p, 80, "DÉVELOPPEUR FULL-STACK · DESIGNER UX/UI", "Mono", 15, "muted", anchor="end")
        c.line(p, 112, w - p, 112)
        c.rich(p - 4, 250, [("Je conçois, je code,", "Serif", "ink")], 112, -2)
        c.rich(p - 4, 360, [("je mets en ", "Serif", "ink"), ("ligne.", "SerifI", "accent")], 112, -2)
        c.line(p, 412, w - p, 412)
        col = (w - 2 * p) / 3
        for i, (k, v) in enumerate(META):
            c.text(p + i * col, 452, k, "Mono", 13, "muted")
            c.text(p + i * col, 482, v, "Sans", 20)
    else:
        w, p = NARROW, 48
        c = Canvas(w, 900, t)
        c.dot(p + 6, 70)
        c.text(p + 24, 76, "LÉO BERNARD", "Mono", 20, "muted")
        c.line(p, 112, w - p, 112)
        for i, s in enumerate(["Je conçois,", "je code,", "je mets en"]):
            c.rich(p - 3, 250 + i * 95, [(s, "Serif", "ink")], 96, -1.5)
        c.rich(p - 3, 535, [("ligne.", "SerifI", "accent")], 96, -1.5)
        c.text(p, 596, "DÉVELOPPEUR FULL-STACK", "Mono", 18, "muted")
        c.text(p, 626, "DESIGNER UX/UI", "Mono", 18, "muted")
        c.line(p, 668, w - p, 668)
        for i, (k, v) in enumerate(META):
            y = 712 + i * 62
            c.text(p, y, k, "Mono", 16, "muted")
            c.text(w - p, y, v, "Sans", 24, anchor="end")
    return c


def section(num, title, sub):
    def draw(t, narrow):
        if not narrow:
            c = Canvas(WIDE, 150, t, card=False)
            c.line(2, 30, WIDE - 2, 30)
            c.text(2, 72, num, "Mono", 14, "muted")
            c.text(64, 112, title, "Serif", 64, track=-1)
            c.text(WIDE - 2, 112, sub.upper(), "Mono", 14, "muted", anchor="end")
        else:
            c = Canvas(NARROW, 210, t, card=False)
            c.line(2, 30, NARROW - 2, 30)
            c.text(2, 80, num, "Mono", 18, "muted")
            c.text(2, 150, title, "Serif", 76, track=-1)
            c.text(2, 190, sub.upper(), "Mono", 16, "muted")
        return c
    return draw


def project(i, name, domain, state, desc, stack):
    num = f"{i:02d}"
    stack_s = " · ".join(stack).upper()

    def draw(t, narrow):
        if not narrow:
            w, p = WIDE, 56
            c = Canvas(w, 320, t)
            c.text(p, 70, num, "Mono", 15, "muted")
            status(c, w - p, 70, state, 15)
            c.text(p - 2, 150, name, "Serif", 68, track=-1)
            c.paragraph(p, 200, desc, w - 2 * p - 120, 21)
            c.line(p, 254, w - p, 254)
            c.text(p, 288, stack_s, "Mono", 14, "muted")
            if domain:
                c.text(w - p, 288, domain, "Sans", 17, "ink", anchor="end")
        else:
            w, p = NARROW, 44
            c = Canvas(w, 10, t)
            c.text(p, 74, num, "Mono", 20, "muted")
            status(c, w - p, 74, state, 20)
            c.text(p - 2, 170, name, "Serif", 84, track=-1)
            y = c.paragraph(p, 232, desc, w - 2 * p, 29, lh=1.42)
            y += 50
            c.line(p, y, w - p, y)
            c.text(p, y + 44, stack_s, "Mono", 18, "muted")
            if domain:
                c.text(p, y + 86, domain, "Sans", 23)
                y += 42
            c.h = int(y + 80)
        return c
    return draw


def parcours(t, narrow):
    if not narrow:
        w, p, row = WIDE, 56, 92
        c = Canvas(w, 2 * 40 + row * len(PARCOURS), t)
        for i, (org, role, stack) in enumerate(PARCOURS):
            y = 40 + i * row
            if i:
                c.line(p, y, w - p, y)
            c.text(p, y + 56, org, "Serif", 40, track=-.5)
            c.text(p + 470, y + 52, role, "Sans", 19)
            c.text(w - p, y + 52, stack.upper(), "Mono", 13, "muted", anchor="end")
    else:
        w, p, row = NARROW, 44, 170
        c = Canvas(w, 40 + row * len(PARCOURS) + 10, t)
        for i, (org, role, stack) in enumerate(PARCOURS):
            y = 30 + i * row
            if i:
                c.line(p, y, w - p, y)
            c.text(p, y + 66, org, "Serif", 50, track=-.5)
            c.text(p, y + 108, role, "Sans", 24)
            c.text(p, y + 144, stack.upper(), "Mono", 17, "muted")
    return c


def outils(t, narrow):
    if not narrow:
        w, p, row = WIDE, 56, 64
        c = Canvas(w, 2 * 32 + row * len(OUTILS), t)
        for i, (k, v) in enumerate(OUTILS):
            y = 32 + i * row
            if i:
                c.line(p, y, w - p, y)
            c.text(p, y + 40, k, "Mono", 14, "muted")
            c.text(p + 260, y + 41, v, "Sans", 21)
    else:
        w, p, row = NARROW, 44, 122
        c = Canvas(w, 2 * 24 + row * len(OUTILS), t)
        for i, (k, v) in enumerate(OUTILS):
            y = 24 + i * row
            if i:
                c.line(p, y, w - p, y)
            c.text(p, y + 46, k, "Mono", 17, "muted")
            c.paragraph(p, y + 86, v, w - 2 * p, 25)
    return c


def main():
    write_all("hero", hero)
    for slug, args in SECTIONS.items():
        write_all(slug, section(*args))
    for i, (slug, *rest) in enumerate(PROJECTS, 1):
        write_all(f"projet-{slug}", project(i, *rest))
    write_all("carte-parcours", parcours)
    write_all("carte-outils", outils)
    print("ok")


if __name__ == "__main__":
    main()
