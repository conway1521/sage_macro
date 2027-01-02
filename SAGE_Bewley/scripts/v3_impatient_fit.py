"""Fit of the impatient group from solved two-asset points, France, G (paper/sage_v3_two_assets.md, Section 11).

    python3 v3_impatient_fit.py LOW DIR [DIR ...] [--at SHARE1 SHARE2]     --at reads one solved fit at given shares. LOW is the group's yearly patience; DIRs hold the solved problems
Four parameters (patience of the others, moving cost, the group's share in each education group) on four moments (median
net wealth 2.955, median cash 0.286, little cash 0.196 and 0.059). The solved points are read between: linear in patience
and in the log of the cost. LOW = 0 means no group. The windfall and the fall are tests and are not fitted."""
import collections, glob, math, sys
import numpy as np
from scipy.optimize import least_squares

AT = None
if "--at" in sys.argv: i = sys.argv.index("--at"); AT = (float(sys.argv[i+1]), float(sys.argv[i+2])); del sys.argv[i:i+3]
low = float(sys.argv[1]); CG = np.concatenate([[0], np.geomspace(1e-5, 16, 1500)]); NG = np.concatenate([[0], np.geomspace(1e-5, 500, 2700)])
P = ("W", "N", "Y", "m", "K"); M = collections.defaultdict(dict)
for d0 in sys.argv[2:]:
    for f in glob.glob(d0 + "/*/v3_two_asset_out.txt"):
        d = {l.split()[0]: np.array([float(x) for x in l.split()[1:]]) for l in open(f)}; m = d["mom"]; YG = d["ygrid"]
        # m: little cash, windfall, floor outlay, moving, none in the second asset, mass at the tops of the two grids
        M[(d["id"][2], d["id"][3])][(int(d["id"][0]), int(d["id"][1]))] = dict(w=d["w"][0], W=np.interp(CG, d["agrid"], d["W"]), N=np.interp(NG, d["ngrid"], d["N"]),
            Y=d["Y"], m=np.array([m[0] + m[1], m[2], m[4], m[3], m[7], m[5], m[6]]), K=d["kol"][:5])
M = {k: v for k, v in M.items() if len(v) == 10}; T = sorted(next(iter(M.values()))); w = {c: next(iter(M.values()))[c]["w"] for c in T}; TW = sum(w.values())
B = sorted({k[0] for k in M if k[0] != low}); XG = sorted(k[1] for k in M if k[0] == low)
def quant(g, c, q):
    c = np.maximum.accumulate(c / c[-1]); k = int(np.searchsorted(c, q))
    return g[0] if k == 0 else g[k] if c[k] <= c[k-1] else g[k-1] + (q - c[k-1]) / (c[k] - c[k-1]) * (g[k] - g[k-1])
def mix(parts): return {c: {p: sum(a * M[k][c][p] for k, a in parts) for p in P} for c in T}
def along(xs, x, f):                                     # two nearest solved values, extended in a line outside them
    if len(xs) == 1: return [(xs[0], 1.0)]
    i = min(max(sum(v <= x for v in xs) - 1, 0), len(xs) - 2); t = (f(x) - f(xs[i])) / (f(xs[i+1]) - f(xs[i])); return [(xs[i], 1 - t), (xs[i+1], t)]
def others(b, x):
    out = []
    for bb, u in along(B, b, float):
        out += [((bb, xx), u * t) for xx, t in along(sorted(k[1] for k in M if k[0] == bb), x, math.log)]
    return mix(out)
def total(b, x, lam):
    pa = others(b, x); gr = mix([((low, xx), t) for xx, t in along(XG, x, math.log)]) if low else pa
    g = lambda p, cs=T: sum(w[c] * ((1 - lam[c[0]-1]) * pa[c][p] + lam[c[0]-1] * gr[c][p]) for c in cs)
    y = 4 * quant(YG, g("Y"), .5); K = g("K"); m = g("m") / TW; f = (1 - K[2]/K[1], 1 - (K[4]/K[3]) / (K[1]/K[0]))
    cell = [g("m", [c for c in T if c[0] == e])[0] / sum(w[c] for c in T if c[0] == e) for e in (1, 2)]
    return dict(nw=quant(NG, g("N"), .5)/y, cash=quant(CG, g("W"), .5)/y, htm=m[0], cell=cell, mpc=m[1], outlay=m[2], moving=m[3], none=m[4], tops=m[5:], fall=sum(f)/2, f=f,
                share=sum(w[c] * lam[c[0]-1] for c in T) / TW)
def fit():
    n = 4 if low else 2; lam = lambda z: (z[2], z[3]) if low else (0, 0)
    def res(z):
        r = total(z[0], math.exp(z[1]), lam(z)); e = [math.log(r["nw"]/2.955)/.05, (r["cash"]-.286)/.03]
        return e + ([(r["cell"][0]-.196)/.03, (r["cell"][1]-.059)/.03] if low else [])
    lo, hi = B[0] - .003, B[-1] + .003; best = None
    for s in (.1, .4):
        for x in (.3, .8):
            o = least_squares(res, [(B[0]+B[-1])/2, math.log(x), s, s/3][:n], bounds=([lo, math.log(.05), 0, 0][:n], [hi, math.log(3), .95, .95][:n]), x_scale=[.001, .3, .1, .1][:n], diff_step=1e-3)
            if best is None or o.cost < best.cost: best = o
    return best.x[0], math.exp(best.x[1]), lam(best.x), best.cost
print("solved points:", ", ".join(f"{b:.4f}/{x:.3g}" for b, x in sorted(M)))
b, x, lam, cost = (B[0], max(k[1] for k in M), AT, 0.0) if AT else fit(); r = total(b, x, lam); xs = [k[1] for k in M]
print(f"FIT group {low:.3f} | others {b:.5f}, cost {x:.3f} quarters of income, share {r['share']:.3f} ({lam[0]:.4f}, {lam[1]:.4f}), distance {cost:.1e}"
      + ("" if B[0] <= b <= B[-1] and min(xs) <= x <= max(xs) else " | OUTSIDE THE SOLVED POINTS"))
print(f"net wealth {r['nw']:.3f} (2.955) cash {r['cash']:.3f} (0.286) little cash {r['htm']:.4f} ({r['cell'][0]:.3f}, {r['cell'][1]:.3f})")
print(f"TESTS windfall {r['mpc']:.4f} (0.26 to 0.40) | fall {r['fall']:.4f} ({r['f'][0]:.4f}, {r['f'][1]:.4f}) (0.09 to 0.135)")
print(f"moving {r['moving']:.4f} | none in the second asset {r['none']:.3f} | tops {r['tops'][0]:.1e} {r['tops'][1]:.1e} | floor outlay {r['outlay']:.6f}")
