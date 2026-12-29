"""What people expect about finding and losing a job, next to what the model assumes. Evidence for paper/sage_v2_beliefs_check.md, no model input.

  survey  ECB Consumer Expectations Survey, quarterly country means and medians (weighted), 2020-Q2 on:
          Q2300 chance of finding a job in the next three months (the unemployed)
          Q2350 chance of losing one's job in the next three months (those in work)
  model   share of the unemployed who have gone back to work within 3, 6, 12 and 24 months, from the exits by duration of
          version 2.1 (data/labour/duration_hazards.csv) and by education (data/labour/exits_by_education.csv), France.
          "stock" is everyone unemployed at a date (spell lengths in steady state), "new" is those who have just lost a job.
          Spells pass through inactivity, and entrants from inactivity start a new spell.

    python3 data/beliefs/job_beliefs.py
"""
import csv, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__)); LAB = os.path.join(HERE, "..", "labour")
URL = "https://data-api.ecb.europa.eu/service/data/CES/Q.FR+DE+IT.ALL.T.{}.NUM_VAR.?detail=dataonly&format=csvdata"
K = 80                                    # quarters of a spell followed
out = []
runs = {q: subprocess.Popen(["curl", "-sL", "-m", "50", URL.format(q)], stdout=subprocess.PIPE) for q in ("Q2300", "Q2350")}
for q, p in runs.items():
    d = {}
    for r in csv.DictReader(p.communicate()[0].decode().splitlines()):
        if r["OBS_VALUE"]: d.setdefault((r["REF_AREA"], r["CES_DENOM"]), {})[r["TIME_PERIOD"]] = float(r["OBS_VALUE"])
    for c in ("FR", "DE", "IT"):
        for k, name in (("WA", "mean"), ("WM", "median"), ("UN", "respondents a wave")):
            x = d[c, k]; out.append(("ECB survey", c, {"Q2300": "find a job, 3 months", "Q2350": "lose the job, 3 months"}[q], name, f"{min(x)} to {max(x)}", round(sum(x.values()) / len(x), 1)))

def back(w, share_inactive, vE, vU):
    """w: exits to work a quarter, by quarters 1, 2, 3 to 4, 5 to 8, 9 on."""
    h = [w[0], w[1], w[2], w[2]] + [w[3]] * 4 + [w[4]] * (K - 8); ex = [a / (1 - share_inactive) for a in h]
    s = [1.0]
    for x in ex[:-1]: s.append(s[-1] * (1 - x))
    res = {}
    for name, u in (("stock", [a / sum(s) for a in s]), ("new", [1.0] + [0.0] * (K - 1))):
        n = e = 0.0; path = []
        for _ in range(8):
            e += sum(a * b for a, b in zip(u, h)) + n * vE
            to_n = sum(a * (c - b) for a, b, c in zip(u, h, ex))
            u, n = [n * vU] + [a * (1 - x) for a, x in zip(u, ex)][:-1], n * (1 - vE - vU) + to_n
            path.append(e)
        res[name] = [path[i] for i in (0, 1, 3, 7)]
    return res

haz = {r[2]: float(r[3]) for r in csv.reader(open(os.path.join(LAB, "duration_hazards.csv"))) if r[:2] == ["FR", "exit hazard a quarter"]}
cases = [("version 2.1, both groups", [haz[k] * (1 - 0.168) for k in ("q1", "q2", "q3-4", "q5-8", "q9+")], 0.168, 0.0305, 0.03681)]
for r in csv.DictReader(l for l in open(os.path.join(LAB, "exits_by_education.csv")) if not l.startswith("#")):
    cases.append((f"exits by education, {r['set']}, " + ("below tertiary", "tertiary")[int(r["group"]) - 1], [float(r[f"to_work_{i}"]) for i in (1, 2, 3, 5, 9)],
                  float(r["share_inactive"]), float(r["inactive_to_work"]), float(r["inactive_to_unemployed"])))
for name, *a in cases:
    for who, v in back(*a).items():
        for m, x in zip((3, 6, 12, 24), v): out.append(("model", "FR", f"back in work, {m} months", f"{name}, {who}", "", round(100 * x, 1)))
with open(os.path.join(HERE, "job_beliefs.csv"), "w", newline="") as f:
    f.write("# per cent; script data/beliefs/job_beliefs.py\n"); w = csv.writer(f); w.writerow(("source", "country", "event", "measure", "period", "value")); w.writerows(out)
for r in out: print(*r, sep=" | ")
