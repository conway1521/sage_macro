"""Scenario minus base by type of place, and for the nation, from the logs of scenario_places.jl.

Reads `{scenario}_{CODE}_P{i}.txt` for scenario in base, benefit, jobloss and place i in 1..3 (1 cities, 2 towns and
suburbs, 3 rural areas) from a directory, and prints, for benefit and for jobloss against base: per place the wellbeing
account's terms (points per head and year, scenario minus base, a gain positive), the unemployment rate, the
hand-to-mouth share, mean consumption and the total budget gap, and the national figure.

    python3 places_diff.py DIRECTORY CODE

The national account figure is the sum over places of the place's points per head times its population weight
(`place_weight` in the logs). Points add across people, so weighting points per head by the population shares is
right. A share or a rate is not averaged this way unless it is a share of all households: the national unemployment rate is
recomputed from the weighted unemployed and employed shares, and the hand-to-mouth share, mean consumption and
budget gap, which are per head of all households, are weighted by population. The base levels by place of commuting, dread
in work, out of work, unemployment and hand-to-mouth are printed first. The terms are not summed.
"""
import math
import os
import re
import sys

PAT = re.compile(r"RESULT (\S+) (\S+)\s*$")
SCENARIOS = ("benefit", "jobloss")
PLACES = (1, 2, 3)
NAMES = {1: "cities", 2: "towns and suburbs", 3: "rural areas"}
LABELS = {
    "dread": "A  dread of a change of status",
    "dread_in_work": "     of which in work",
    "dread_out_of_work": "     of which out of work",
    "unemployed_beyond_income": "A  out of work beyond income (unemployed)",
    "inactive_beyond_income": "A  out of work beyond income (inactive)",
    "job_search": "     of which job search",
    "unemployed_rest": "     of which the rest",
    "taking_part": "S  taking part",
    "air_quality": "E  air quality",
    "commuting": "E  commuting (Stutzer and Frey 2008)",
}


def read(path):
    """The RESULT lines of a log, in order of appearance."""
    d = {}
    for line in open(path, errors="replace"):
        m = PAT.search(line)
        if not m:
            continue
        k, v = m.group(1), m.group(2)
        try:
            d[k] = float(v)
        except ValueError:
            d[k] = v
    return d


def fmt(x, w=11, p=6):
    return f"{x:{w}.{p}f}" if isinstance(x, float) and not math.isnan(x) else f"{'n/a':>{w}}"


def load(directory, code):
    runs = {}
    for scen in ("base",) + SCENARIOS:
        for i in PLACES:
            path = os.path.join(directory, f"{scen}_{code}_P{i}.txt")
            d = read(path) if os.path.isfile(path) else {}
            if d and "place_index" not in d:
                print(f"warning: {path} has no place lines (not a finished scenario_places.jl run?)")
            runs[(scen, i)] = d
    return runs


def term_keys(runs):
    keys = []
    for d in runs.values():
        for k in d:
            if k.startswith("term_") and k.endswith("_points") and k not in keys:
                keys.append(k)
    return keys


def label(k):
    key = k[len("term_"):-len("_points")]
    return LABELS.get(key, key)


def weights(runs):
    w = {}
    for i in PLACES:
        for scen in ("base",) + SCENARIOS:
            v = runs[(scen, i)].get("place_weight")
            if isinstance(v, float):
                w[i] = v
                break
    return w


def wsum(w, vals):
    """The population-weighted sum over places, NaN if any place is missing."""
    if any(i not in w or not isinstance(vals.get(i), float) or math.isnan(vals[i]) for i in PLACES):
        return math.nan
    return sum(w[i] * vals[i] for i in PLACES)


def unemployment_rate(runs, scen, w):
    """The national unemployment rate from the weighted unemployed and employed shares of households."""
    u = wsum(w, {i: runs[(scen, i)].get("unemployed_share") for i in PLACES})
    e = wsum(w, {i: runs[(scen, i)].get("employed_share") for i in PLACES})
    return u / (u + e) if not math.isnan(u + e) else math.nan


def diff_of(runs, scen, i, key):
    b, s = runs[("base", i)].get(key), runs[(scen, i)].get(key)
    return s - b if isinstance(b, float) and isinstance(s, float) else math.nan


def row(lab, vals, nat):
    print(f"  {lab:<44}" + "".join(fmt(vals[i], 19) for i in PLACES) + fmt(nat, 14))


def header():
    print(f"  {'':<44}" + "".join(f"{NAMES[i]:>19}" for i in PLACES) + f"{'nation':>14}")


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    directory, code = argv[0], argv[1].upper()
    runs = load(directory, code)
    missing = [f"{s}_{code}_P{i}.txt" for (s, i), d in runs.items() if not d]
    if missing:
        print("missing or empty: " + ", ".join(missing))
    w = weights(runs)
    print("=" * 100)
    print(f"{code}: scenarios by type of place (scenario_places.jl)")
    print("=" * 100)
    print("population weights: " + ", ".join(f"{NAMES[i]} {w.get(i, math.nan):.4f}" for i in PLACES))
    commute = {i: runs[("base", i)].get("place_commute_minutes", math.nan) for i in PLACES}
    print("mean one-way commute, minutes (of those who commute): " + ", ".join(f"{NAMES[i]} {fmt(commute[i], 5, 0)}" for i in PLACES))

    print("\nbase levels by place (points per head and year for the account rows)")
    header()
    for k in ("term_commuting_points", "term_dread_points", "term_dread_in_work_points", "term_dread_out_of_work_points",
              "term_unemployed_beyond_income_points"):
        vals = {i: runs[("base", i)].get(k, math.nan) for i in PLACES}
        row(label(k), vals, wsum(w, vals))
    for key, lab in (("unemployment_rate", "unemployment rate (labour force)"), ("hand_to_mouth", "hand-to-mouth share")):
        vals = {i: runs[("base", i)].get(key, math.nan) for i in PLACES}
        nat = unemployment_rate(runs, "base", w) if key == "unemployment_rate" else wsum(w, vals)
        row(lab, vals, nat)

    keys = term_keys(runs)
    for scen in SCENARIOS:
        print("\n" + "-" * 100)
        print(f"{scen} minus base")
        print("-" * 100)
        print("wellbeing account, points per head and year (a gain is positive; nation = sum of weight times place; the terms are not summed)")
        header()
        for k in keys:
            vals = {i: diff_of(runs, scen, i, k) for i in PLACES}
            if all(math.isnan(v) for v in vals.values()):
                continue
            row(label(k), vals, wsum(w, vals))
        print("\nstandard outcomes (nation: population-weighted, the unemployment rate recomputed from its parts)")
        header()
        vals = {i: diff_of(runs, scen, i, "unemployment_rate") for i in PLACES}
        nat = unemployment_rate(runs, scen, w) - unemployment_rate(runs, "base", w)
        row("unemployment rate (labour force)", vals, nat)
        for key, lab in (("hand_to_mouth", "hand-to-mouth share"), ("consumption", "mean consumption per head"),
                         ("budget_gap", "budget gap, total (outlay less tax held)")):
            vals = {i: diff_of(runs, scen, i, key) for i in PLACES}
            row(lab, vals, wsum(w, vals))
    print()


if __name__ == "__main__":
    main(sys.argv[1:])
