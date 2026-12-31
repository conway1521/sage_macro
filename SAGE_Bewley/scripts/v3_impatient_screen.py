"""What a group of impatient households could deliver, France, G (paper/sage_v3_two_assets.md, Section 10).

    python3 v3_impatient_screen.py MAPDIR SCREENLOG
Patient households: the two-asset map (run 52743330026), read between its points in patience and the log of the cost.
Impatient households: v3_impatient_screen.jl. For each level of impatience, patience and the cost are set to median net
wealth 2.955 and median cash 0.286 again, and the group's share in each education group to the share with little cash
(0.196, 0.059), or one common share to the windfall. An estimate, not a solve: the taxes are held."""
import glob, math, sys
import numpy as np
from scipy.optimize import least_squares

MED = None
CG = np.concatenate([[0], np.geomspace(1e-5, 16, 1500)]); NG = np.concatenate([[0], np.geomspace(1e-5, 200, 2500)])
def quant(g, c, q):
    c = np.maximum.accumulate(c / c[-1]); k = int(np.searchsorted(c, q))
    return g[0] if k == 0 else g[k] if c[k] <= c[k-1] else g[k-1] + (q - c[k-1]) / (c[k] - c[k-1]) * (g[k] - g[k-1])

M = {}                                                         # (beta, cost) -> (cell, type) -> pieces
for f in glob.glob(sys.argv[1] + "/*/v3_two_asset_out.txt"):
    d = {l.split()[0]: np.array([float(x) for x in l.split()[1:]]) for l in open(f)}
    m = d["mom"]
    M.setdefault((d["id"][2], d["id"][3]), {})[(int(d["id"][0]), int(d["id"][1]))] = dict(w=d["w"][0], W=np.interp(CG, d["agrid"], d["W"]),
        N=np.interp(NG, d["ngrid"], d["N"]), Y=d["Y"], m=np.array([m[0] + m[1], m[2], m[4]]), K=d["kol"][:5]); YG = d["ygrid"]
B = sorted({k[0] for k in M}); X = sorted({k[1] for k in M}); T = sorted(M[B[0], X[0]]); LX = [math.log(x) for x in X]
P = ("W", "N", "Y", "m", "K")
def patient(b, lx):
    u = (b - B[0]) / (B[1] - B[0]); i = 0 if lx < LX[1] else 1; t = (lx - LX[i]) / (LX[i+1] - LX[i])
    return {c: {p: (1-u)*((1-t)*M[B[0], X[i]][c][p] + t*M[B[0], X[i+1]][c][p]) + u*((1-t)*M[B[1], X[i]][c][p] + t*M[B[1], X[i+1]][c][p]) for p in P} for c in T}
I = {}; cur = None
for l in open(sys.argv[2], errors="ignore"):
    if "SCREEN " not in l: continue
    k, *v = l.split("SCREEN ", 1)[1].split()
    if k in ("median", "agrid", "ygrid", "id", "W", "Y", "m", "K"): v = np.array([float(x) for x in v])
    else: continue
    if k == "agrid": ag = v
    elif k == "id": cur = I.setdefault(v[0], {}).setdefault((int(v[1]), int(v[2])), {})
    elif k == "W": cur["W"] = np.interp(CG, ag, v); cur["N"] = np.interp(NG, ag, v)
    elif k in ("Y", "K"): cur[k] = v
    elif k == "m": cur["m"] = v
w = {c: M[B[0], X[0]][c]["w"] for c in T}
def total(b, lx, lam, low):
    pa = patient(b, lx); g = lambda p, cs=T: sum(w[c] * ((1 - lam[c[0]-1]) * pa[c][p] + lam[c[0]-1] * (I[low][c][p] if low else 0)) for c in cs)
    y = 4 * quant(YG, g("Y"), 0.5); K = g("K"); m = g("m") / sum(w.values())
    cell = [g("m", [c for c in T if c[0] == e])[0] / sum(w[c] for c in T if c[0] == e) for e in (1, 2)]
    f = ((1 - K[2]/K[1]) + (1 - (K[4]/K[3]) / (K[1]/K[0]))) / 2
    return dict(nw=quant(NG, g("N"), .5)/y, cash=quant(CG, g("W"), .5)/y, htm=m[0], cell=cell, mpc=m[1], fall=f, share=sum(w[c]*lam[c[0]-1] for c in T)/sum(w.values()))
def show(tag, x, lam, r):
    print(f"{tag} | patience {x[0]:.4f} cost {math.exp(x[1]):.2f} | share {r['share']:.3f} ({lam[0]:.3f}, {lam[1]:.3f}) | wealth {r['nw']:.2f} cash {r['cash']:.3f} | little cash {r['htm']:.3f} ({r['cell'][0]:.3f}, {r['cell'][1]:.3f}) | windfall {r['mpc']:.3f} | fall {r['fall']:.3f}{' | OUTSIDE THE MAP' if not (B[0] <= x[0] <= B[1] and LX[0] <= x[1] <= LX[-1]) else ''}")
def fit(low, mode):
    def res(z):
        lam = (z[2], z[3]) if mode == "cash" else (z[2], z[2]); r = total(z[0], z[1], lam, low)
        e = [math.log(r["nw"]/2.955)/.05, (r["cash"]-.286)/.03]
        return e + ([(r["cell"][0]-.196)/.03, (r["cell"][1]-.059)/.03] if mode == "cash" else [(r["mpc"]-.33)/.05])
    n = 4 if mode == "cash" else 3; best = None
    for s in (.08, .25):
        o = least_squares(res, [.972, math.log(.25), s, s/2][:n], bounds=([.965, math.log(.05), 0, 0][:n], [.985, math.log(1.2), .9, .9][:n]), x_scale=[.001, .3, .1, .1][:n], diff_step=1e-3)
        if best is None or o.cost < best.cost: best = o
    z = best.x; lam = (z[2], z[3]) if mode == "cash" else (z[2], z[2]); show(f"{low:.3f} {'share to little cash' if mode == 'cash' else 'share to windfall   '}", z, lam, total(z[0], z[1], lam, low))
x0 = (.97205, math.log(.25)); show("no group, read between the points (solved: 2.92, 0.288, 0.095, 0.166, 0.067)", x0, (0, 0), total(*x0, (0, 0), None))
for low in sorted(I):
    n = sum(w[c]*I[low][c]["m"] for c in T) / sum(w.values()); K = sum(w[c]*I[low][c]["K"] for c in T)
    print(f"impatient alone {low:.3f}: little cash {n[0]:.3f}, windfall {n[1]:.3f}, fall {((1-K[2]/K[1]) + (1-(K[4]/K[3])/(K[1]/K[0])))/2:.3f}")
for mode in ("cash", "windfall"):
    for low in sorted(I): fit(low, mode)
