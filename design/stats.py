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

from kit import G_BODY, G_DISPLAY, G_LABEL, GLOBAL, NARROW, WIDE, Canvas, write_all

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
    maj = f"Mis à jour le {today.day} {MOIS[today.month - 1]} {today.year}"
    figures = [(fr(d["contributions"]), "Contributions, 12 mois"), (fr(d["commits"]), "Commits, 12 mois"),
               (fr(d["prs"]), "Pull requests"), (fr(d["repos"]), "Dépôts")]
    peak = sorted(d["days"])[int(len(d["days"]) * .95)] if d["days"] else 1
    cells = [None] * d["first_weekday"] + d["days"]  # 0 = dimanche

    def draw(t, narrow):
        bars = t["bars"]
        if not narrow:
            w = WIDE
            c = Canvas(w, 10, t)
            col = w / 4
            for i, (n, label) in enumerate(figures):
                c.text(i * col - 4, 96, n, 92, G_DISPLAY)
                c.text(i * col, 134, label, 14, G_LABEL, "muted")
            y = 176
            c.line(0, y, w, y)
            c.text(0, y + 48, "Langages", 14, G_LABEL, "muted")
            langs = top_langs(d["langs"], 5)
            x0, bw = 220, w - 220
            x = x0
            for j, (_, share) in enumerate(langs):
                c.rect(x, y + 34, bw * share - 3, 14, bars[min(j, 4)], rx=3)
                x += bw * share
            x = x0
            for j, (name, share) in enumerate(langs):
                c.rect(x, y + 78, 12, 12, bars[min(j, 4)], rx=3)
                x += 20 + c.text(x + 20, y + 90, name, 18, G_BODY)
                x += 8 + c.text(x + 8, y + 90, f"{share * 100:.0f}\u00a0%", 16, G_BODY, "muted") + 36
            y += 130
            c.line(0, y, w, y)
            c.text(0, y + 48, "Activité", 14, G_LABEL, "muted")
            weeks = (len(cells) + 6) // 7
            gx0 = 220
            step = (w - gx0) / weeks
            for k, n in enumerate(cells):
                if n is not None:
                    c.rect(gx0 + (k // 7) * step, y + 32 + (k % 7) * step, step - 3, step - 3, t["cells"][level(n, peak)], rx=2)
            y += 32 + 7 * step + 46
            c.text(0, y, maj, 14, G_LABEL, "muted")
            c.text(w, y, "Dépôts publics et privés", 14, G_LABEL, "muted", anchor="end")
            c.h = y + 20
        else:
            w = NARROW
            c = Canvas(w, 10, t)
            for i, (n, label) in enumerate(figures):
                x, y = (i % 2) * w / 2, 100 + (i // 2) * 160
                c.text(x - 4, y, n, 100, G_DISPLAY)
                c.text(x, y + 42, label, 18, G_LABEL, "muted")
            y = 330
            c.line(0, y, w, y)
            c.text(0, y + 54, "Langages", 18, G_LABEL, "muted")
            langs = top_langs(d["langs"], 4)
            x = 0
            for j, (_, share) in enumerate(langs):
                c.rect(x, y + 80, w * share - 4, 18, bars[min(j, 4)], rx=4)
                x += w * share
            for j, (name, share) in enumerate(langs):
                yy = y + 156 + j * 52
                c.rect(0, yy - 18, 18, 18, bars[min(j, 4)], rx=4)
                c.text(32, yy, name, 27, G_BODY)
                c.text(w, yy, f"{share * 100:.0f}\u00a0%", 24, G_BODY, "muted", anchor="end")
            y = y + 156 + len(langs) * 52
            c.line(0, y, w, y)
            c.text(0, y + 54, "Activité, 6 derniers mois", 18, G_LABEL, "muted")
            start = max(0, (len(cells) + 6) // 7 - 26) * 7
            recent = cells[start:]
            weeks = (len(recent) + 6) // 7
            step = w / weeks
            for k, n in enumerate(recent):
                if n is not None:
                    c.rect((k // 7) * step, y + 84 + (k % 7) * step, step - 4, step - 4, t["cells"][level(n, peak)], rx=3)
            y += 84 + 7 * step + 50
            c.text(0, y, maj, 18, G_LABEL, "muted")
            c.h = y + 20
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
    write_all("chiffres-carte", draw_factory(data), GLOBAL)
    print("ok", {k: v for k, v in data.items() if k not in ("days", "langs")})


if __name__ == "__main__":
    main()
