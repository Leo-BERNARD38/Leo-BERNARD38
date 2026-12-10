"""Carte « Chiffres » : interroge GitHub (dépôts publics ET privés) et dessine assets/chiffres-carte-*.svg.

Lancé chaque jour par .github/workflows/metrics.yml avec le secret METRICS_TOKEN
(token du propriétaire du profil : c'est ce qui donne accès aux dépôts privés).

En local, sans token :  python design/stats.py --demo
"""

import datetime as dt
import json
import os
import random
import sys
import urllib.request

from kit import NARROW, WIDE, Canvas, write_all

IGNORED = {"HTML", "CSS", "SCSS", "Shell", "PowerShell", "Batchfile", "Dockerfile", "Makefile", "PLpgSQL"}
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]

QUERY = """
query($cursor: String) {
  viewer {
    pullRequests { totalCount }
    contributionsCollection {
      totalCommitContributions
      contributionCalendar { totalContributions weeks { contributionDays { contributionCount date } } }
    }
    repositories(ownerAffiliations: OWNER, isFork: false, first: 100, after: $cursor) {
      totalCount
      pageInfo { hasNextPage endCursor }
      nodes { languages(first: 20) { edges { size node { name } } } }
    }
  }
}
"""


def gql(token, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        body = json.load(r)
    if "errors" in body:
        sys.exit(f"GitHub GraphQL : {body['errors']}")
    return body["data"]["viewer"]


def fetch(token):
    langs, cursor, first = {}, None, None
    while True:
        v = gql(token, {"cursor": cursor})
        first = first or v
        repos = v["repositories"]
        for node in repos["nodes"]:
            for e in node["languages"]["edges"]:
                langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]
        if not repos["pageInfo"]["hasNextPage"]:
            break
        cursor = repos["pageInfo"]["endCursor"]
    cc = first["contributionsCollection"]
    days = [d["contributionCount"] for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    return {
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"],
        "prs": first["pullRequests"]["totalCount"],
        "repos": first["repositories"]["totalCount"],
        "langs": langs,
        "days": days,
        "first_weekday": dt.date.fromisoformat(cc["contributionCalendar"]["weeks"][0]["contributionDays"][0]["date"]).isoweekday() % 7,
    }


def demo():
    random.seed(4)
    days = [max(0, int(random.gauss(8, 9))) if random.random() > .25 else 0 for _ in range(365)]
    return {"contributions": sum(days), "commits": 3521, "prs": 1051, "repos": 24, "days": days, "first_weekday": 3,
            "langs": {"TypeScript": 34_200_000, "Python": 529_000, "JavaScript": 2_570_000, "PHP": 5_790_000, "Astro": 175_000, "GLSL": 42_000}}


def fr(n):
    return f"{n:,}".replace(",", " ")


def top_langs(langs, k):
    items = sorted(((n, s) for n, s in langs.items() if n not in IGNORED), key=lambda x: -x[1])
    total = sum(s for _, s in items) or 1
    head = [(n, s / total) for n, s in items[:k]]
    rest = 1 - sum(p for _, p in head)
    if rest > 0.005:
        head.append(("Autres", rest))
    return head


def level(n, peak):
    if n == 0:
        return 0
    return min(4, 1 + int(3 * n / max(peak, 1)))


def draw_factory(d):
    today = dt.date.today()
    maj = f"MIS À JOUR LE {today.day} {MOIS[today.month - 1].upper()} {today.year}"
    figures = [(fr(d["contributions"]), "CONTRIBUTIONS · 12 MOIS"), (fr(d["commits"]), "COMMITS · 12 MOIS"),
               (fr(d["prs"]), "PULL REQUESTS"), (fr(d["repos"]), "DÉPÔTS")]
    peak = sorted(d["days"])[int(len(d["days"]) * .95)] if d["days"] else 1
    # Le calendrier commence au jour de semaine du premier jour (0 = dimanche).
    cells = [None] * d["first_weekday"] + d["days"]

    def draw(t, narrow):
        ramp = [t["cells"][4], t["cells"][3], t["cells"][2], t["cells"][1], t["rule"]]
        if not narrow:
            w, p = WIDE, 56
            c = Canvas(w, 10, t)
            col = (w - 2 * p) / 4
            for i, (n, label) in enumerate(figures):
                x = p + i * col
                c.text(x - 2, 120, n, "Serif", 76, track=-1)
                c.text(x, 156, label, "Mono", 13, "muted")
            y = 196
            c.line(p, y, w - p, y)
            c.text(p, y + 46, "LANGAGES", "Mono", 13, "muted")
            langs = top_langs(d["langs"], 5)
            x0, bw = p + 200, w - 2 * p - 200
            x = x0
            for j, (_, share) in enumerate(langs):
                c.rect(x, y + 36, max(bw * share - 3, 2), 12, ramp[min(j, 4)], rx=3)
                x += bw * share
            x = x0
            for j, (name, share) in enumerate(langs):
                c.dot(x + 5, y + 84, r=5, fill=ramp[min(j, 4)])
                c.text(x + 18, y + 90, name, "Sans", 17)
                c.text(x + 18 + len(name) * 10.4 + 10, y + 90, f"{share * 100:.0f} %", "Mono", 13, "muted")
                x += 18 + len(name) * 10.4 + 10 + 60
            y += 128
            c.line(p, y, w - p, y)
            c.text(p, y + 46, "ACTIVITÉ", "Mono", 13, "muted")
            weeks = (len(cells) + 6) // 7
            gx0 = p + 200
            step = (w - p - gx0) / weeks
            size = step - 3
            for k, n in enumerate(cells):
                if n is None:
                    continue
                c.rect(gx0 + (k // 7) * step, y + 32 + (k % 7) * step, size, size, t["cells"][level(n, peak)], rx=2)
            y += 32 + 7 * step + 40
            c.text(p, y, maj, "Mono", 12, "muted")
            c.text(w - p, y, "DÉPÔTS PUBLICS ET PRIVÉS", "Mono", 12, "muted", anchor="end")
            c.h = int(y + 40)
        else:
            w, p = NARROW, 44
            c = Canvas(w, 10, t)
            half = (w - 2 * p) / 2
            for i, (n, label) in enumerate(figures):
                x, y = p + (i % 2) * half, 120 + (i // 2) * 150
                c.text(x - 2, y, n, "Serif", 84, track=-1)
                c.text(x, y + 38, label.replace(" · ", " "), "Mono", 15, "muted")
            y = 330
            c.line(p, y, w - p, y)
            c.text(p, y + 50, "LANGAGES", "Mono", 17, "muted")
            langs = top_langs(d["langs"], 4)
            x = p
            for j, (_, share) in enumerate(langs):
                c.rect(x, y + 76, max((w - 2 * p) * share - 4, 3), 16, ramp[min(j, 4)], rx=4)
                x += (w - 2 * p) * share
            for j, (name, share) in enumerate(langs):
                yy = y + 146 + j * 48
                c.dot(p + 8, yy - 9, r=8, fill=ramp[min(j, 4)])
                c.text(p + 30, yy, name, "Sans", 25)
                c.text(w - p, yy, f"{share * 100:.0f} %", "Mono", 18, "muted", anchor="end")
            y = y + 146 + len(langs) * 48
            c.line(p, y, w - p, y)
            c.text(p, y + 50, "ACTIVITÉ · 6 DERNIERS MOIS", "Mono", 17, "muted")
            start = max(0, (len(cells) + 6) // 7 - 26) * 7
            recent = cells[start:]
            weeks = (len(recent) + 6) // 7
            step = (w - 2 * p) / weeks
            for k, n in enumerate(recent):
                if n is None:
                    continue
                c.rect(p + (k // 7) * step, y + 80 + (k % 7) * step, step - 4, step - 4, t["cells"][level(n, peak)], rx=3)
            y += 80 + 7 * step + 50
            c.text(p, y, maj, "Mono", 15, "muted")
            c.h = int(y + 44)
        return c
    return draw


def main():
    if "--demo" in sys.argv:
        data = demo()
    else:
        token = os.environ.get("METRICS_TOKEN")
        if not token:
            sys.exit("METRICS_TOKEN manquant (ou --demo).")
        data = fetch(token)
    write_all("chiffres-carte", draw_factory(data))
    print("ok", {k: v for k, v in data.items() if k not in ("days", "langs")})


if __name__ == "__main__":
    main()
