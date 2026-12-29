"""Version 3, France: exits from unemployment to work and to inactivity, estimated together by education.

Version 2.1 gives both education groups the same exits and splits them by flows of persons aged 15 to 74. Here:
  shape       five exit rates by duration, falling, fitted to the unemployed by duration, ages 25 to 64 (lfsa_ugad)
  scale       one factor a group on the exit rates (proportional hazards), to its long-term share of the unemployed,
              ages 25 to 64 (lfst_r_lfu2ltu over lfst_r_lfu3pers)
  inactivity  one share of exits a group. Tertiary: what holds the inactive at the group's target with no flow from work.
              Below tertiary: so that, over both groups, the unemployed who are inactive a year later are as many as in
              EU-SILC (ilc_lvhl30, own account of main activity)
  the rest    job loss and the flow from work to inactivity, by group, to the unemployment rate and the inactive share, as
              version 2.1. Inactivity to work: ages 25 to 54 (inactive_exit_prime_age.csv). To unemployment: version 2.1's.
Two sets are written, because the surveys disagree on how fast the unemployed return to work:
  durations   the scale from the long-term shares above (the main set: version 2.1's rule, durations set the exits)
  oneyear     both scales lowered by one factor until the unemployed in work a year later are as many as in the Labour
              Force Survey (lfsi_long_a). The ratio of the two groups' scales is kept. Its long-term shares are too high.
Years 2015 to 2019 and 2022 to 2024. Labour force data are of persons: none was found for main earners.

    python3 data/labour/exits_by_education.py
"""
import csv, json, os, subprocess
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
Y = [str(y) for y in (2015, 2016, 2017, 2018, 2019, 2022, 2023, 2024)]
API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
Q = dict(ugad="lfsa_ugad?geo=FR&sex=T&unit=THS_PER&age=Y25-64", ltu="lfst_r_lfu2ltu?geo=FR&sex=T&age=Y25-64&unit=THS_PER",
         une="lfst_r_lfu3pers?geo=FR&sex=T&unit=THS_PER", silc="ilc_lvhl30?geo=FR&sex=T&unit=PC", lfs="lfsi_long_a?geo=FR&sex=T&unit=PC_UNE")
run = {k: subprocess.Popen(["curl", "-s", "-m", "50", API + q + "&" + "&".join("time=" + y for y in Y)], stdout=subprocess.PIPE) for k, q in Q.items()}
DATA = {k: json.loads(p.communicate()[0]) for k, p in run.items()}

def mean(name, **sel):
    d = DATA[name]; out = []
    for y in Y:
        i = 0
        for k, n in zip(d["id"], d["size"]):
            c = d["dimension"][k]["category"]["index"]; w = y if k == "time" else sel.get(k)
            assert w is not None or n == 1, (name, k)
            i = i * n + (c[w] if w is not None else 0)
        out.append(d["value"].get(str(i), np.nan))
    assert np.isfinite(out).all(), (name, sel, out)
    return float(np.mean(out))

BANDS = [["M_LT1", "M1-2"], ["M3-5"], ["M6-11"], ["M12-17"], ["M18-23"], ["M24-47"], ["M_GE48"]]
QS = [(1, 1), (2, 2), (3, 4), (5, 6), (7, 8), (9, 16), (17, 400)]
band = np.array([sum(mean("ugad", duration=b) for b in g) for g in BANDS]); band /= band.sum()
ages = ("Y25-34", "Y35-44", "Y45-54", "Y55-64"); lev = (("ED0-2", "ED3_4"), ("ED5-8",))
long_ = [sum(mean("ltu", isced11=e) for e in l) / sum(mean("une", isced11=e, age=a) for e in l for a in ages) for l in lev]
silc_n = mean("silc", wstatus="INAC", wstatusp="UNE") / 100; lfs_e = mean("lfs", wstatus="UNE_EMP") / 100
rows = {r["code"]: r for r in csv.DictReader(l for l in open(os.path.join(HERE, "..", "country_labour_participation.csv")) if not l.startswith("#"))}["FR"]
share = np.array([1 - float(rows["share_high"]), float(rows["share_high"])])
u = [float(rows[f"delta_{g}"]) / (float(rows[f"delta_{g}"]) + float(rows["f_find"])) for g in ("low", "high")]
man = {l.split(",")[1]: l.split(",")[2] for l in open(os.path.join(HERE, "..", "manual_inputs.csv")) if l.startswith("FR,")}
jobless = [float(man["jobless_low"]), float(man["jobless_high"])]
vE = float([l for l in open(os.path.join(HERE, "inactive_exit_prime_age.csv")) if l.startswith("FR,Y25-54,mean")][0].split(",")[3]) / 100
vU = float([l for l in open(os.path.join(HERE, "duration_hazards.csv")) if l.startswith("FR,quarterly flow,inactive to unemployed")][0].split(",")[3])

ex = lambda h: np.r_[h[0], h[1], h[2], h[2], [h[3]] * 4]
def stock(h):
    x = np.r_[ex(h), np.full(392, h[4])]; s = np.r_[1, np.cumprod(1 - x)[:-1]]; m = np.array([s[a-1:b].sum() for a, b in QS]); return m / m.sum()
def fit_shape():
    res = lambda y: np.log(stock(np.cumprod(y))) - np.log(band); x = np.array([.4, .9, .7, .9, .5]); lam = 1e-3; r = res(x)
    for _ in range(300):
        A = np.column_stack([(res(x - e) - r) / -1e-7 for e in np.eye(5) * 1e-7]); H = A.T @ A
        n = np.clip(x - np.linalg.solve(H + lam * np.diag(np.diag(H) + 1e-12), A.T @ r), 1e-4, 1.0); rn = res(n)
        if rn @ rn < r @ r: x, r, lam = n, rn, lam / 3
        else: lam *= 5
    return np.cumprod(x), np.abs(r).max()
def root(f, a, b):
    assert f(a) < 0 < f(b), ("no root", f(a), f(b))
    for _ in range(60):
        c = (a + b) / 2; a, b = (c, b) if f(c) < 0 else (a, c)
    return (a + b) / 2
scale = lambda h, k: 1 - (1 - h) ** k
longshare = lambda h: stock(h)[3:].sum()
def spell(h): S = np.r_[1, np.cumprod(1 - ex(h))]; return S[:8].sum() + S[8] / h[4]            # mean quarters unemployed
target = lambda g: max((jobless[g] - u[g]) / (1 - u[g]), 0.005)                               # inactive share, version 2.1's rule
def target_n(g):
    return 0.005 if jobless[g] - u[g] * (1 - 0.005) <= 0.005 else target(g)
def group(g, h, q):
    """Stationary shares by exact balance: job loss, flow from work to inactivity, and the one-year moves of the unemployed."""
    T = spell(h); N = target_n(g); io = (N * (vE + vU) - q * u[g] * (1 - N) / T) / ((1 - u[g]) * (1 - N))
    if io < 0: io = 0.0; A = q * u[g] / T / (vE + vU); N = A / (1 + A)
    a = u[g] * (1 - N) / T; dl = (a - N * vU) / ((1 - u[g]) * (1 - N)); P = np.zeros((11, 11)); x = ex(h)
    for k in range(8): P[k, 8] = (1 - q) * x[k]; P[k, 10] = q * x[k]; P[k, k + 1 if k < 7 else 9] = 1 - x[k]
    P[8] = 0; P[8, 8] = 1 - dl - io; P[8, 0] = dl; P[8, 10] = io
    P[9, 8] = (1 - q) * h[4]; P[9, 10] = q * h[4]; P[9, 9] = 1 - h[4]; P[10, 8] = vE; P[10, 0] = vU; P[10, 10] = 1 - vE - vU
    S = np.r_[1, np.cumprod(1 - x)]; w = np.r_[S[:8], S[8] / h[4]]; w /= w.sum(); U = [0, 1, 2, 3, 4, 5, 6, 7, 9]
    m = np.zeros(11); m[U] = w * u[g] * (1 - N); m[8] = (1 - u[g]) * (1 - N); m[10] = N
    assert np.abs(P.T @ m - m).max() < 1e-12 and np.abs(P.sum(1) - 1).max() < 1e-12
    r = w @ np.linalg.matrix_power(P, 4)[U]; return dict(dl=dl, io=io, N=N, U=u[g] * (1 - N), y=np.array([r[8], r[U].sum(), r[10]]))
qcap = lambda g, h: target_n(g) * (vE + vU) * spell(h) / (u[g] * (1 - target_n(g)))
def pooled(R): w = share * [r["U"] for r in R]; w /= w.sum(); return w[0] * R[0]["y"] + w[1] * R[1]["y"], w

h0, worst = fit_shape(); k0 = [root(lambda k: long_[g] - longshare(scale(h0, k)), .1, 6) for g in (0, 1)]
def solve(m):
    H = [scale(h0, k * m) for k in k0]; q1 = qcap(1, H[1]); hi = group(1, H[1], q1)
    q0 = root(lambda q: pooled([group(0, H[0], q), hi])[0][2] - silc_n, 0, qcap(0, H[0])); return H, (q0, q1)
print("targets: long-term %.3f %.3f | a year on, inactive %.4f (EU-SILC), in work %.4f (LFS) | inactive share %.4f %.4f" % (*long_, silc_n, lfs_e, target_n(0), target_n(1)))
print("shape", np.round(h0, 4), "largest log residual %.3f" % worst, "scales", np.round(k0, 3))
m1 = root(lambda m: pooled([group(g, solve(m)[0][g], solve(m)[1][g]) for g in (0, 1)])[0][0] - lfs_e, .2, 1.0)
with open(os.path.join(HERE, "exits_by_education.csv"), "w") as f:
    f.write("# France, exits a quarter by education (1 below tertiary, 2 tertiary); script data/labour/exits_by_education.py\n")
    f.write("set,group,to_work_1,to_work_2,to_work_3,to_work_5,to_work_9,share_inactive,inactive_to_work,inactive_to_unemployed,unemployment_rate,inactive_target,job_loss,work_to_inactive\n")
    for name, m in (("durations", 1.0), ("oneyear", m1)):
        H, q = solve(m); R = [group(g, H[g], q[g]) for g in (0, 1)]; y, w = pooled(R)
        print(f"\n{name}: a year on, work {y[0]:.3f} unemployed {y[1]:.3f} inactive {y[2]:.3f} | long-term share {longshare(H[0]):.3f} {longshare(H[1]):.3f}")
        for g in (0, 1):
            print("  group", g + 1, "exits", np.round(H[g], 4), "to inactivity %.4f of them, first quarter %.4f" % (q[g], q[g] * H[g][0]), "| job loss %.5f, into inactivity %.5f, inactive %.4f" % (R[g]["dl"], R[g]["io"], R[g]["N"]))
            f.write(",".join([name, str(g + 1)] + [f"{x:.8f}" for x in (*((1 - q[g]) * H[g]), q[g], vE, vU, u[g], target_n(g), R[g]["dl"], R[g]["io"])]) + "\n")
