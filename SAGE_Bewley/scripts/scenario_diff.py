"""Scenario minus base, from the logs of scenario_wellbeing.jl.

Reads the `RESULT key value` lines of a base run and a scenario run for each country and prints, per country, the
wellbeing account's terms (points per head and year, the job-search part shown separately), the standard outcomes, the
budget gap, and the consumption-equivalent welfare change (the formula of `welfare_ce` in sage_modular.jl, from the
runs' expected values by part).

    python3 scenario_diff.py base_FR.txt scenario_FR.txt [base_DE.txt scenario_DE.txt ...]

Paths come in pairs, base first. Positive differences in the account's terms are gains in life-satisfaction points. A
positive consumption equivalent is the share of consumption, in every period and state, that the baseline's households
would need in addition to be as well off as in the scenario (the scenario is better). The parts of the equivalent are each
part's change alone, as `welfare_ce` reports them, and do not sum to the total.
"""
import math
import re
import sys

BY = 1.96105  # the Green Book bridge of wellbeing_terms.jl: points = BY * log(1 - share of consumption lost)

PAT = re.compile(r"RESULT (\S+) (\S+)\s*$")

TERMS = [  # key, label, nested (a part of the line above, not added to it)
    ("dread", "A  dread of a change of status", False),
    ("unemployed_beyond_income", "A  out of work beyond income (unemployed)", False),
    ("job_search", "   of which job search", True),
    ("unemployed_rest", "   of which the rest", True),
    ("inactive_beyond_income", "A  out of work beyond income (inactive)", False),
    ("taking_part", "S  taking part", False),
    ("air_quality", "E  air quality", False),
    ("commuting", "E  commuting (Stutzer and Frey 2008)", False),
]
# Others' unemployment as the alternative to dread in work (Clark, Knabe and Raetzel 2010, Labour Economics 17(1), 52-61,
# GSOEP fixed effects): -0.0095 life-satisfaction points per percentage point of the unemployment rate for employed men
# (Table 3, between the -0.009 and -0.010 of columns 1 and 3). Women's estimate is insignificant and is set to zero, with an
# equal split by sex (a stated normalisation), which halves the coefficient.
CKR_MEN = -0.0095
CKR_FEMALE_SHARE = 0.5
OUTCOMES = [
    ("unemployment_rate", "unemployment rate (labour force)"),
    ("unemployed_share", "unemployed share of households"),
    ("inactive_share", "inactive share of households"),
    ("out_of_work_share", "out of work (unemployed and inactive)"),
    ("months_out_of_work_36", "months out of work after job loss (cap 36)"),
    ("months_out_of_work_48", "months out of work after job loss (cap 48)"),
    ("hand_to_mouth", "hand-to-mouth share"),
    ("participation_rate", "participation rate (S)"),
    ("consumption", "mean consumption per head"),
    ("consumption_employed", "mean consumption, in work"),
    ("consumption_out_of_work", "mean consumption, out of work"),
    ("mean_income", "mean income"),
    ("mpc", "MPC within the quarter"),
    ("fall_kolsrud", "fall in consumption on job loss"),
    ("search_cost_out", "search cost (share of consumption, out of work)"),
]
BUDGET = [
    ("tax_lump_sum_total", "lump-sum tax paid per head"),
    ("budget_gap_floor", "budget gap, floor"),
    ("budget_gap_ui", "budget gap, insurance (closed form, first round)"),
    ("budget_gap", "budget gap, total (outlay less tax held)"),
]


def read(path):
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


def ce(dw, vc, gamma):
    """The consumption equivalent of a change dw in value, welfare_ce's formula."""
    x = 1 + dw / vc
    return x ** (1 / (1 - gamma)) - 1 if x > 0 else math.nan


def pts(x):
    """A share of consumption lost, in life-satisfaction points (`pts` in wellbeing_terms.jl)."""
    return BY * math.log(1 - x) if x < 1 else math.nan


def dread_split(d):
    """Dread's points per head and year in work and out of work: each status's consumption equivalent, converted
    as the total is, times that status's share of households. Their sum differs a little from the total because the
    conversion is concave."""
    need = ["dread_ce_in_work", "dread_ce_out_of_work", "employed_share", "out_of_work_share"]
    if any(k not in d for k in need):
        return math.nan, math.nan
    return d["employed_share"] * pts(d["dread_ce_in_work"]), d["out_of_work_share"] * pts(d["dread_ce_out_of_work"])


def fmt(x, w=11, p=6):
    return f"{x:{w}.{p}f}" if isinstance(x, float) and not math.isnan(x) else f"{'n/a':>{w}}"


def line(label, b, s, key, nested=False, p=6):
    if key not in b and key not in s:
        return
    bb = b.get(key, math.nan)
    ss = s.get(key, math.nan)
    d = ss - bb if isinstance(bb, float) and isinstance(ss, float) else math.nan
    print(f"  {label:<52}{fmt(bb, p=p)}{fmt(ss, p=p)}{fmt(d, p=p)}")


def block(title, rows, b, s, p=6):
    print(f"\n{title}")
    print(f"  {'':<52}{'base':>11}{'scenario':>11}{'difference':>11}")
    for r in rows:
        line(r[1], b, s, r[0], p=p)


def welfare(b, s):
    need = ["welfare_V", "welfare_Vc", "welfare_gamma"]
    if any(k not in b or k not in s for k in need):
        print("\nconsumption-equivalent welfare: the logs lack the welfare lines")
        return
    g = b["welfare_gamma"]
    vc = b["welfare_Vc"]
    rest_b = b["welfare_V"] - b["welfare_Vc"] - b["welfare_Ve"] - b["welfare_Vb"] - b["welfare_Vd"] - b["welfare_Vk"]
    rest_s = s["welfare_V"] - s["welfare_Vc"] - s["welfare_Ve"] - s["welfare_Vb"] - s["welfare_Vd"] - s["welfare_Vk"]
    print("\nconsumption-equivalent welfare, scenario against base (share of consumption; decision utility, steady states)")
    print(f"  {'total':<30}{fmt(ce(s['welfare_V'] - b['welfare_V'], vc, g), 11, 6)}")
    if all(k in d for d in (b, s) for k in ("welfare_Vd",)):
        print(f"  {'total without dread':<30}{fmt(ce((s['welfare_V'] - s['welfare_Vd']) - (b['welfare_V'] - b['welfare_Vd']), vc, g), 11, 6)}")
    for name, key in (("consumption", "Vc"), ("time", "Ve"), ("belonging", "Vb"), ("dread", "Vd"), ("search", "Vk")):
        k = "welfare_" + key
        if k in b and k in s:
            print(f"  {'  part: ' + name:<30}{fmt(ce(s[k] - b[k], vc, g), 11, 6)}")
    print(f"  {'  part: choice and the rest':<30}{fmt(ce(rest_s - rest_b, vc, g), 11, 6)}")
    for c in (1, 2):
        kv, kc = f"welfare_cell{c}_V", f"welfare_cell{c}_Vc"
        if all(k in d for d in (b, s) for k in (kv, kc)):
            print(f"  {'  cell ' + str(c):<30}{fmt(ce(s[kv] - b[kv], b[kc], g), 11, 6)}")
    # by status: each economy averaged over its own population in that status, so a change in who is out of work
    # (more recent job losers, fewer long-term inactive) moves these lines without anyone being better off
    for c, name in ((1, "in work today (own mix)"), (2, "out of work today (own mix)")):
        kv, kc = f"welfare_status{c}_V", f"welfare_status{c}_Vc"
        if all(k in d for d in (b, s) for k in (kv, kc)):
            print(f"  {'  ' + name:<30}{fmt(ce(s[kv] - b[kv], b[kc], g), 11, 6)}")


def main(argv):
    if len(argv) < 2 or len(argv) % 2:
        sys.exit(__doc__)
    for i in range(0, len(argv), 2):
        b, s = read(argv[i]), read(argv[i + 1])
        if not b or not s:
            print(f"\n{argv[i]} / {argv[i + 1]}: no RESULT lines found")
            continue
        for tag, d, path in (("base", b, argv[i]), ("scenario", s, argv[i + 1])):
            if "code" not in d:
                print(f"warning: {path} has no code line (not a finished run?)")
        code, cfg, scen = s.get("code", "?"), s.get("cfg", "?"), s.get("scenario", "?")
        print("=" * 100)
        print(f"{code} {cfg}: {scen} minus base   (base run: {b.get('scenario', '?')}, dread {b.get('dread_mode', '?')} -> {s.get('dread_mode', '?')})")
        print("=" * 100)
        print("\nwellbeing account, points per head and year (a gain is positive; the parts of job search are within the line above, the terms are not summed)")
        print(f"  {'':<52}{'base':>11}{'scenario':>11}{'difference':>11}")
        for k, label, nested in TERMS:
            line(label, b, s, "term_" + k + "_points")
            if k == "dread":
                (bi, bo), (si, so) = dread_split(b), dread_split(s)
                if not math.isnan(bi + si):
                    for lab, x, y in (("   of which in work", bi, si), ("   of which out of work", bo, so)):
                        print(f"  {lab:<52}{fmt(x)}{fmt(y)}{fmt(y - x)}")
                    rb = b.get("term_dread_points", math.nan) - bi - bo
                    rs = s.get("term_dread_points", math.nan) - si - so
                    print(f"  {'   residual of the split':<52}{fmt(rb)}{fmt(rs)}{fmt(rs - rb)}")
        # the alternative to dread in work: a difference only (the level of the term is not meaningful), points per head and year
        if all(k in d for d in (b, s) for k in ("unemployment_rate", "employed_share")):
            du = 100 * (s["unemployment_rate"] - b["unemployment_rate"])         # percentage points
            alt = s["employed_share"] * CKR_MEN * CKR_FEMALE_SHARE * du
            lab = "alternative to dread in work: others' unemployment"
            print(f"  {lab:<52}{'':>11}{'':>11}{fmt(alt)}")
            print(f"  {'   (Clark et al. 2010; replaces dread in work, NOT added to it)':<52}")
        print("\nthe same as a share of consumption")
        for k, label, nested in TERMS:
            line(label, b, s, "term_" + k + "_share")
        block("standard outcomes", OUTCOMES, b, s)
        block("budget (tax held at the baseline's)", BUDGET, b, s)
        welfare(b, s)
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
