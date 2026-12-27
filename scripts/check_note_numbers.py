#!/usr/bin/env python3
"""Check the main numbers of paper/sage_v2_note.md against archived GitHub Actions run logs.

Usage: python3 scripts/check_note_numbers.py [--logs DIR] [--note FILE]

DIR holds logs/<run id>.zip as returned by the Actions logs API. It defaults to $SAGE_RUN_LOGS, then
~/research/sage_run_logs_archive. The script only reads. A printed value passes if it is the logged value rounded to
the printed number of decimals (allowing for the rounding already in the log). Exit status 1 on any mismatch or any
value that could not be found.

Not checked here, because no run log produces them: survey and HFCS values, values from the literature, the data
inputs, and the numbers in the note that are not listed below.
"""
import argparse
import csv
import io
import math
import os
import re
import sys
import zipfile

ap = argparse.ArgumentParser()
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ap.add_argument("--logs", default=os.environ.get("SAGE_RUN_LOGS", os.path.expanduser("~/research/sage_run_logs_archive")))
ap.add_argument("--note", default=os.path.join(root, "paper", "sage_v2_note.md"))
ap.add_argument("--brief", default=os.path.join(root, "paper", "sage_brief.md"))
args = ap.parse_args()
note = open(args.note, encoding="utf-8").read().split("\n")

C = ("FR", "DE", "IT")
NAME = dict(FR="France", DE="Germany", IT="Italy")
cache, results = {}, []          # results: (status, label, printed, logged, run)


def log(run):
    if run not in cache:
        z = zipfile.ZipFile(os.path.join(args.logs, "logs", f"{run}.zip"))
        lines = []
        for n in z.namelist():
            lines += [re.sub(r"^\ufeff?\S+Z ", "", l) for l in z.read(n).decode("utf-8", "replace").split("\n")]
        cache[run] = "\n".join(lines)
    return cache[run]


def get(run, pattern, group=1):
    m = re.search(pattern, log(run), re.M)
    if not m:
        raise LookupError(f"pattern not in log: {pattern}")
    return float(m.group(group))


def result(run, key):
    return get(run, rf"^RESULT {key} (\S+)")


def row(header, label):
    """Cells of the row starting with `label` in a table whose header line contains `header` (several tables may)."""
    inside = False
    for l in note:
        if not l.startswith("|"):
            inside = False
            continue
        inside = inside or header in l
        cells = [c.strip() for c in l.strip().strip("|").split("|")]
        if inside and cells[0].startswith(label):
            return cells[1:]
    raise LookupError(f"no row '{label}' under '{header}'")


def nums(cell):
    return re.findall(r"(?<![\w.])[-+]?\d+\.\d+", cell)


def cell(header, label, col, k=0):
    return lambda: nums(row(header, label)[col])[k]


def prose(pattern, group=1):
    def f():
        m = re.search(pattern, "\n".join(note))
        if not m:
            raise LookupError(f"not in note: {pattern}")
        return m.group(group)
    return f


def check(label, printed, logged, run, logged_dp=4):
    try:
        p, x = printed(), logged()
    except (LookupError, FileNotFoundError, StopIteration, IndexError) as e:
        results.append(("MISSING", label, "?", str(e), run))
        return
    dp = len(p.split(".")[1]) if "." in p else 0
    ok = abs(float(p) - x) <= 0.5 * 10 ** -dp + 0.5 * 10 ** -logged_dp + 1e-12
    results.append(("ok" if ok else "MISMATCH", label, p, f"{x:.5f}", run))


# 7.1 fit. G rows come from the places runs ("the nation"), G+A rows from the national baseline scenario runs.
G_RUN = dict(FR="41463837125", DE="41413826976", IT="41413830926")
BASE = dict(FR="46944543521", DE="46944561624", IT="46944580132")
FIT = "hand-to-mouth (target)"
for c in C:
    pat = rf"^{c} G quarterly, the nation.*hand-to-mouth (\S+?), MPC 12 months (\S+?), fall (\S+?),"
    for col, g, what in ((0, 1, "hand-to-mouth"), (1, 2, "MPC 12 months"), (2, 3, "fall on job loss")):
        check(f"7.1 {NAME[c]} G, {what}", cell(FIT, f"{NAME[c]} G", col),
              lambda: get(G_RUN[c], pat, g), G_RUN[c])
    for col, key in ((0, "hand_to_mouth"), (1, "mpc12"), (2, "fall_kolsrud")):
        check(f"7.1 {NAME[c]} G+A, {key}", cell(FIT, f"{NAME[c]} G+A", col), lambda: result(BASE[c], key), BASE[c])
for i, c in enumerate(C):
    check(f"7.1 {c} MPC within a quarter (prose)",
          prose(r"Within a quarter the MPC of G\+A with search is ([\d.]+), ([\d.]+) and ([\d.]+)", i + 1),
          lambda: result(BASE[c], "mpc"), BASE[c])

# 7.1 windfall by year and by liquid wealth quintile
IMPC = dict(FR="41214724000", DE="41222041740", IT="41222044187")
for c in C:
    for k in range(3):
        check(f"7.1 {NAME[c]} windfall year {k + 1}", cell("| year 1 |", NAME[c], k),
              lambda: get(IMPC[c], r"by year: \[" + r"[\d.]+, " * k + r"([\d.]+)"), IMPC[c])
    check(f"7.1 {NAME[c]} windfall five years", cell("| year 1 |", NAME[c], 3),
          lambda: get(IMPC[c], r"cumulative after 5 years ([\d.]+)"), IMPC[c])
    for k in range(5):
        check(f"7.1 {NAME[c]} MPC quintile {k + 1}", cell("| year 1 |", NAME[c], 4, k),
              lambda: get(IMPC[c], r"quintile Q1\.\.Q5: \[" + r"[\d.]+, " * k + r"([\d.]+)"), IMPC[c])

# 7.2 responses to benefits
BEN = dict(FR="40473991613", DE="40391703819", IT="40442596284")
DUR = dict(FR="40544796982", DE="40544813305", IT="40544829310")
PBD = dict(FR=["40474000854"], DE=["40391717538", "40391733342"], IT=["40442602140"])
LUMP = dict(FR="40495494330", DE="40399879775", IT="40451799296")
COH = dict(FR=BEN["FR"], DE=DUR["DE"], IT=BEN["IT"])
T = "| | France | Germany | Italy |"
for col, c in enumerate(C):
    check(f"7.2 {NAME[c]} level elasticity, chance of work", cell(T, "benefit level, elasticity of the chance", col),
          lambda: get(BEN[c], r"as an elasticity to a 10% rise (\S+)"), BEN[c])
    check(f"7.2 {NAME[c]} level elasticity, time out of work", cell(T, "benefit level, elasticity of time", col),
          lambda: get(DUR[c], r"duration elasticity ([\d.]+);"), DUR[c])
    for k, run in enumerate(PBD[c]):
        # the cell reads "0.115 (12 to 15), 0.109 (12 to 18)": only the decimals are entitlement effects
        check(f"7.2 {NAME[c]} entitlement effect {k + 1}", cell(T, "entitlement, months", col, k),
              lambda: get(run, r"capped at 36: \S+ -> \S+ ([\d.]+) a month"), run)

    def share():
        lump = get(LUMP[c], r"cohort: lump sum.*log change (-?[\d.]+)")
        ben = get(COH[c], r"job losers' cohort: .*log change (-?[\d.]+)")
        return lump / ben
    check(f"7.2 {NAME[c]} liquidity share", cell(T, "liquidity share", col), share, f"{LUMP[c]}/{COH[c]}", 3)

# 7.3 wellbeing account. The in-work and out-of-work split is recomputed as wellbeing_terms.jl does it, with the
# points-per-log-consumption factor taken from the run's own total dread row.
GS = dict(FR="47038982748", DE="47039024595", IT="47039065807")
ACC = dict(FR="40474020279", DE="40405707779", IT="40442614309")
W = "points per head and year"
for col, c in enumerate(C):
    b = BASE[c]
    for label, key in (("out of work beyond income", "term_unemployed_beyond_income_points"),
                       ("inactive beyond income", "term_inactive_beyond_income_points"),
                       ("dread of a change", "term_dread_points"),
                       ("of which job search", "term_job_search_points"),
                       ("air quality", "term_air_quality_points")):
        check(f"7.3 {NAME[c]} {label}", cell(W, label, col), lambda: result(b, key), b)

    def split(out):
        factor = result(b, "term_dread_points") / math.log(1 - result(b, "term_dread_share"))
        share = result(b, "employed_share")
        ce = result(b, "dread_ce_out_of_work" if out else "dread_ce_in_work")
        return ((1 - share) if out else share) * factor * math.log(1 - ce)
    check(f"7.3 {NAME[c]} dread, of which in work", cell(W, "of which in work", col), lambda: split(False), b)
    check(f"7.3 {NAME[c]} dread, of which out of work", cell(W, "of which out of work", col), lambda: split(True), b)
    check(f"7.3 {NAME[c]} taking part", cell(W, "taking part", col),
          lambda: result(GS[c], "term_taking_part_points"), GS[c])

    def commute():
        m = get(ACC[c], r"commuting ([\d.]+) minutes")
        u = result(GS[c], "unemployment_rate")
        return -(1 - u) * (0.0054 * m - 0.000035 * m * m)
    check(f"7.3 {NAME[c]} commuting (rebuilt from logged minutes)", cell(W, "commuting", col), commute,
          f"{ACC[c]}/{GS[c]}", 2)
for c, run, i in (("DE", "40545112151", 1), ("IT", "40545125709", 2)):
    check(f"7.3 {c} dread with the coming quarter's lottery",
          prose(r"it is (-[\d.]+) in Germany and (-[\d.]+) in Italy, about half", i),
          lambda: get(run, r"dread of a change of status\s+(-[\d.]+)"), run)

# 7.3 dread with the job-loss gap rescaled
RES = dict(FR="47007576024", DE="47007580037", IT="47007584423")
for col, c in enumerate(C):
    r_ = RES[c]
    T5 = "| | France | Germany | Italy |"

    def t5(label):
        def f():
            line = next(l for l in note if l.startswith(f"| {label}"))
            return nums(line.strip("|").split("|")[col + 1])[0]
        return f
    check(f"7.3 {NAME[c]} k*", t5("k at the Swedish"), lambda: result(r_, "k_star"), r_)
    check(f"7.3 {NAME[c]} dread k=1", t5("Dread, points per head and year, k = 1"),
          lambda: result(r_, "k1_dread_points"), r_)
    check(f"7.3 {NAME[c]} dread k=0.5", t5("Dread, k = 0.5"), lambda: result(r_, "k0p5_dread_points"), r_)
    check(f"7.3 {NAME[c]} dread k=k*", t5("Dread, at the Swedish"), lambda: result(r_, "kstar_dread_points"), r_)
    check(f"7.3 {NAME[c]} model's fall", t5("Model's fall on the Swedish"), lambda: result(BASE[c], "fall_kolsrud"), BASE[c])

# the same at the French fall over six months, and that fall itself (probe_v2_job_loss_six_months.jl)
FRENCH = dict(FR="52070046293", DE="52070042152", IT="52070044186")
SIX = {("FR", "G"): "52070029451", ("FR", "GA"): "52070031595", ("DE", "G"): "52070033708",
       ("DE", "GA"): "52070035778", ("IT", "G"): "52070037943", ("IT", "GA"): "52070040320"}
F = r"([-\d.]+)"
SIXROW = rf",overall,income_fall,{F},{F},{F},cons_fall,{F},{F},{F},pass_through,{F},{F},{F}"
for col, c in enumerate(C):
    r_ = FRENCH[c]

    def t6(label):
        return lambda: nums(next(l for l in note if l.startswith(f"| {label}")).strip("|").split("|")[col + 1])[0]
    check(f"7.3 {NAME[c]} k at the French fall", t6("k at the French"), lambda: result(r_, "k_star"), r_)
    check(f"7.3 {NAME[c]} dread at the French fall", t6("Dread, at the French"),
          lambda: result(r_, "base_kstar_total"), r_)
    check(f"7.3 {NAME[c]} model's fall over six months", t6("Model's fall over six"),
          lambda: get(SIX[c, "GA"], rf"^res,{c},GA{SIXROW}", 6), SIX[c, "GA"])
for (c, cfg), r_ in SIX.items():
    for k, g in enumerate((4, 5, 6, 3, 9)):
        check(f"7.1 {NAME[c]} {cfg} six months, column {k + 1}",
              cell("spending, months 0 to 2", f"{NAME[c]} {'G+A' if cfg == 'GA' else 'G'}, six months", k),
              lambda: get(r_, rf"^res,{c},{cfg}{SIXROW}", g), r_)

# 7.1 saving accounts counted as liquid
BROAD = {("FR", "G"): "52056140970", ("DE", "G"): "52056152764", ("IT", "G"): "52056163492",
         ("DE", "GA"): "52056174761", ("IT", "GA"): "52056186273"}
for (c, cfg), pattern, k in ((("FR", "G"), r"MPC then falls from 0\.73 to ([\d.]+) under G", 1),
                             (("DE", "G"), r"Germany's falls from 0\.54 to ([\d.]+) and", 1),
                             (("IT", "G"), r"Italy's from 0\.41 to ([\d.]+), both", 1),
                             (("DE", "GA"), r"With A on they are ([\d.]+) in Germany and ([\d.]+) in Italy", 1),
                             (("IT", "GA"), r"With A on they are ([\d.]+) in Germany and ([\d.]+) in Italy", 2)):
    r_ = BROAD[c, cfg]
    check(f"7.1 {NAME[c]} {cfg} MPC, saving accounts counted", prose(pattern, k),
          lambda: float(re.findall(r"MPC 12m ([\d.]+)", log(r_))[-1]), r_)

# 7.5 places
PL = {"G+E": G_RUN,
      "G+S+E": dict(FR="41463841905", DE="41463851550", IT="41463861040"),
      "G+S+A+E": dict(FR="41766863686", DE="41463856189", IT="41716645241")}
CFG = {"G+E": "G", "G+S+E": "GS", "G+S+A+E": "GSA"}
HDR = {"G+E": "| | France | Germany | Italy |", "G+S+E": "| G+S+E |", "G+S+A+E": "| G+S+A+E |"}
PLACES = ("cities", "towns and suburbs", "rural areas")


def place(run, p, what):
    return get(run, rf"^  {p}\s+.*?{what} ([\d.]+)")


def nation(run, c, cfg, with_e, what):
    head = rf"^{c} {CFG[cfg]} quarterly with E" if with_e else rf"^{c} {CFG[cfg]} quarterly, the nation"
    return get(run, head + rf".*?{what} ([\d.]+)")


for cfg, runs in PL.items():
    for col, c in enumerate(C):
        r_ = runs[c]
        rows = []
        if cfg != "G+S+E":
            rows += [("hand-to-mouth, nation without E", 0, False, "hand-to-mouth"),
                     ("hand-to-mouth, nation " + ("with E" if cfg == "G+E" else "without E"),
                      0 if cfg == "G+E" else 1, True, "hand-to-mouth")]
        if cfg == "G+E":
            rows = [("hand-to-mouth, nation without E", 0, False, "hand-to-mouth"),
                    ("hand-to-mouth, nation with E", 0, True, "hand-to-mouth"),
                    ("share out of work, without E", 0, False, "unemployment"),
                    ("share out of work, without E", 1, True, "unemployment")]
        else:
            rows += [("participation, nation without E", 0, False, "participation"),
                     ("participation, nation without E", 1, True, "participation"),
                     ("multiplier of participation", 0, True, "multiplier")]
        for label, k, with_e, what in rows:
            check(f"7.5 {cfg} {NAME[c]} {what}, nation {'with' if with_e else 'without'} E",
                  cell(HDR[cfg], label, col, k), lambda: nation(r_, c, cfg, with_e, what), r_)
        for what in (("hand-to-mouth", "unemployment") if cfg == "G+E" else
                     ("participation",) if cfg == "G+S+E" else ("hand-to-mouth", "participation")):
            # the logs print as "unemployment" the share out of work (unemployed and inactive)
            lab = "share out of work" if what == "unemployment" else what
            for k, p in enumerate(PLACES):
                check(f"7.5 {cfg} {NAME[c]} {lab}, {p}", cell(HDR[cfg], f"{lab}, cities", col, k),
                      lambda: place(r_, p, what), r_)
# share out of work with places on, G+S+A+E: at the calibration and with dread out of choices (note and brief)
for run, pattern, k, what in (
        ("41463856189", r"against ([\d.]+) and ([\d.]+) at the calibration", 1, "DE share out of work, calibration"),
        ("41716645241", r"against ([\d.]+) and ([\d.]+) at the calibration", 2, "IT share out of work, calibration"),
        ("42282103306", r"choices, ([\d.]+) in Germany and ([\d.]+) in Italy", 1, "DE share out of work, dread out of choices"),
        ("44166800346", r"choices, ([\d.]+) in Germany and ([\d.]+) in Italy", 2, "IT share out of work, dread out of choices")):
    c = "DE" if what.startswith("DE") else "IT"
    check(f"7.5 {what}", prose(pattern, k), lambda: nation(run, c, "G+S+A+E", True, "unemployment"), run)
for run, pattern, what in (
        ("42282110503", r"With job search off, the shares by place are ([\d.]+), ([\d.]+) and ([\d.]+)", "DE search off"),
        ("42282103306", r"With dread in wellbeing only, they are ([\d.]+), ([\d.]+) and ([\d.]+)", "DE dread out of choices"),
        ("44166800346", r"its shares are ([\d.]+), ([\d.]+) and ([\d.]+) against", "IT dread out of choices")):
    for k, p in enumerate(PLACES):
        check(f"7.5 {what}, {p}", prose(pattern, k + 1), lambda: place(run, p, "hand-to-mouth"), run)

# The brief's two scenarios (G+A): each scenario run against its base run, as scenario_diff.py differences them.
brief = open(args.brief, encoding="utf-8").read()
JOB = dict(FR="46944556227", DE="46944574371", IT="46944592863")
UP = dict(FR="46944550011", DE="46944567638", IT="46944585337")
BY = 1.96105


def scenario(c, run):
    b = BASE[c]

    def v(k, r_=run):
        return result(r_, k)

    def d(k):
        return v(k) - v(k, b)

    def split(out):
        key, sh = (("dread_ce_out_of_work", "out_of_work_share") if out else ("dread_ce_in_work", "employed_share"))
        return BY * (v(sh) * math.log(1 - v(key)) - v(sh, b) * math.log(1 - v(key, b)))

    def welfare(without):
        def value(r_):
            return v("welfare_V", r_) - (v("welfare_Vd", r_) if without else 0.0)
        x = 1 + (value(run) - value(b)) / v("welfare_Vc", b)
        return 100 * (x ** (1 / (1 - v("welfare_gamma", b))) - 1)
    return dict(
        unemp=lambda: 100 * d("unemployment_rate"),
        cons=lambda: 100 * d("consumption") / v("consumption", b),
        cons_out=lambda: 100 * d("consumption_out_of_work") / v("consumption_out_of_work", b),
        lost=lambda: BY * math.log(v("consumption") / v("consumption", b)),
        din=lambda: split(False), dout=lambda: split(True), dall=lambda: d("term_dread_points"),
        oow=lambda: d("term_unemployed_beyond_income_points") + d("term_inactive_beyond_income_points"),
        fin=lambda: BY * math.log(1 - v("budget_gap") / v("consumption")),
        w=lambda: welfare(False), wnd=lambda: welfare(True))


def brief_cells(label, occurrence=0):
    lines = [l for l in brief.split("\n") if l.startswith(f"| {label}")]
    return [c_.strip() for c_ in lines[occurrence].strip("|").split("|")][1:]


def signed(cell_):
    return re.sub(r"[+%]", "", cell_.replace("\u2212", "-"))


ROWS = (("Unemployment rate", 0, "unemp", JOB), ("Consumption per head", 0, "cons", JOB),
        ("Lost consumption", 0, "lost", JOB), ("Dread, in work", 0, "din", JOB), ("Dread, out of work", 0, "dout", JOB),
        ("Out of work, beyond income", 0, "oow", JOB), ("Cost of financing the extra", 0, "fin", JOB),
        ("Standard welfare (consumption", 0, "w", JOB), ("Standard welfare without dread", 0, "wnd", JOB),
        ("Unemployment rate", 1, "unemp", UP), ("Consumption of those out of work", 0, "cons_out", UP),
        ("Consumption, in WELLBYs", 0, "lost", UP), ("Dread, in work", 1, "din", UP), ("Dread, out of work", 1, "dout", UP),
        ("Out of work, beyond income", 1, "oow", UP), ("Cost of financing, in", 0, "fin", UP),
        ("Standard welfare, before", 0, "w", UP), ("Standard welfare without dread", 1, "wnd", UP))
for col, c in enumerate(C):
    for label, occ, key, runs in ROWS:
        check(f"brief {NAME[c]} {'job loss' if runs is JOB else 'benefit'} {label}",
              lambda: signed(brief_cells(label, occ)[col]), lambda: scenario(c, runs[c])[key](), runs[c])


def share(c, dread):
    s = scenario(c, JOB[c])
    beyond = s["oow"]() + (s[dread]() if dread else 0.0)
    return 100 * beyond / (s["lost"]() + s["fin"]() + beyond)


def bound(pattern, group):
    def f():
        m = re.search(pattern, brief)
        if not m:
            raise LookupError(f"not in brief: {pattern}")
        return m.group(group)
    return f


for label, pattern, dread in (("in work", r"make up (\d+) to (\d+) per cent of the total cost", "din"),
                              ("all dread", r"counting all of it, (\d+) to (\d+) per cent", "dall"),
                              ("no dread", r"the share is still (\d+) to (\d+) per cent", None)):
    for k, agg in ((1, min), (2, max)):
        def printed(k=k, pattern=pattern):
            return bound(pattern, k)()
        try:
            x = float(printed())
            y = agg(share(c, dread) for c in C)
            results.append(("ok" if abs(x - y) <= 0.5 else "MISMATCH", f"brief share {label} {agg.__name__}", str(x), f"{y:.2f}", "JOB"))
        except (LookupError, FileNotFoundError) as e:
            results.append(("MISSING", f"brief share {label}", "?", str(e), "JOB"))

# results/*.csv are transcriptions of the note, or of the brief for the scenarios: every number in them must appear
# somewhere in its document
SOURCES = {"scenarios_wellbeing.csv": ("brief", brief.replace("\u2212", "-"))}
NOTE_SOURCE = ("note", "\n".join(note))
csv_bad = []
res_dir = os.path.join(root, "results")
for f in sorted(os.listdir(res_dir)):
    if f.endswith(".csv"):
        doc, text = SOURCES.get(f, NOTE_SOURCE)
        for r_ in list(csv.reader(io.StringIO(open(os.path.join(res_dir, f)).read())))[1:]:
            for x in (n for v in r_ for n in nums(v)):
                if x.lstrip("+") not in text and x not in text:
                    csv_bad.append(f"{f}: {x} in row '{r_[0]}' is not in the {doc}")

bad = [r for r in results if r[0] != "ok"]
for s, label, p, x, run in bad:
    print(f"{s}: {label}: note {p}, log {x} (run {run})")
for line in csv_bad:
    print("CSV: " + line)
print(f"{len(results)} values checked, {len(results) - len(bad)} agree, "
      f"{sum(r[0] == 'MISMATCH' for r in bad)} mismatch, {sum(r[0] == 'MISSING' for r in bad)} not found; "
      f"{len(csv_bad)} CSV values not in their document")
sys.exit(1 if bad or csv_bad else 0)
