"""Rough arithmetic behind the table in ROADMAP.md: the total effect of benefits up 10 per cent once longer spells are charged to
the budget and firms respond. It scales version 2.1's published terms and solves nothing. Points of life satisfaction a head.

  total = consumption + dread + k * out of work beyond income + financing * (1 + k * elasticity of time out of work)
  k     1 with no response by firms, 0.735 as in Austria (Lalive, Landais and Zweimueller, IZA DP 7650: wedge 0.265),
        2 as in Germany (Hochmuth and co-authors, IZA DP 12260: firms' response as large as the households')
A 10 per cent rise with elasticity e lengthens spells by 10e per cent, so the outlay rises by e times the first-round cost.

    python3 data/labour/firm_response_rough.py
"""
import csv, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "results")
rows = lambda f: list(csv.DictReader(l for l in open(os.path.join(R, f)) if not l.startswith("#")))
T = {r["term"]: r for r in rows("scenarios_wellbeing.csv") if r["scenario"] == "unemployment benefits up 10 per cent"}
E = next(r for r in rows("benefit_response.csv") if r["measure"] == "benefit level, elasticity of time out of work")
small = dict(France=0.002, Germany=0.001, Italy=0.001)          # dread with the fall in spending shrunk to the Swedish 4.4 per cent
for size in ("full", "small"):
    for c in ("France", "Germany", "Italy"):
        t = {k: float(v[c]) for k, v in T.items()}; e = float(E[c])
        dread = t["dread, in work"] + t["dread, out of work"] if size == "full" else small[c]
        f = lambda k, fin: t["consumption"] + dread + k * t["out of work, beyond income"] + t["financing the benefits"] * fin
        print(size, "dread", c, {n: round(v, 4) for n, v in (("as published", f(1, 1)), ("no firm response", f(1, 1 + e)), ("Austria", f(.735, 1 + .735 * e)), ("Germany", f(2, 1 + 2 * e)))})
