"""Adds up the household problems of v3_two_asset.jl, one line a point (paper/sage_v3_two_assets.md).

    python3 v3_two_asset_reduce.py DIR      DIR holds one folder a problem, each with v3_two_asset_out.txt
Targets: HFCS 2021, households not retired, saving accounts counted as cash; the fall is Bonnet and co-authors (2024)."""
import collections, glob, os, sys

def quant(grid, cdf, q):                       # as cdf_quantile (agency_core.jl)
    t = q * cdf[-1]
    k = next((i for i, v in enumerate(cdf) if v >= t), len(cdf))
    if k == 0: return grid[0]
    if k == len(cdf): return grid[-1]
    lo, hi = cdf[k - 1], cdf[k]
    return grid[k] if hi <= lo else grid[k - 1] + (t - lo) / (hi - lo) * (grid[k] - grid[k - 1])

pts = collections.defaultdict(list)
for f in glob.glob(os.path.join(sys.argv[1], "*", "v3_two_asset_out.txt")):
    d = {l.split()[0]: [float(x) for x in l.split()[1:]] for l in open(f)}
    pts[tuple(d["id"][2:]) + tuple(d.get("leave", [0.0, 1.0]))].append(d)
print("targets: net wealth 2.955, cash 0.286 | tests: little cash 0.139 (0.196, 0.059), 12 months 0.33, fall 0.1127")
for key in sorted(pts):
    ds = pts[key]; W = sum(d["w"][0] for d in ds)
    add = lambda k, sel=ds: [sum(d["w"][0] * d[k][i] for d in sel) for i in range(len(sel[0][k]))]
    y = 4 * quant(ds[0]["ygrid"], add("Y"), 0.5); m = [v / W for v in add("mom")]; K = add("kol")
    f1 = 1 - K[2] / K[1]; f2 = 1 - (K[4] / K[3]) / (K[1] / K[0])
    cell = []
    for c in (1, 2):
        s = [d for d in ds if d["id"][0] == c]; ws = sum(d["w"][0] for d in s)
        cell.append(sum(d["w"][0] * (d["mom"][0] + d["mom"][1]) for d in s) / ws if s else float("nan"))
    nw = quant(ds[0]["ngrid"], add("N"), 0.5) / y; cash = quant(ds[0]["agrid"], add("W"), 0.5) / y
    L = add("work") if all("work" in d for d in ds) else None
    if L: print(f"leaving {key[4]:.4f} job loss x {key[5]:.2f}: {L[3] / L[0]:.5f} a quarter | cash of job losers over those in work, means, {L[4] / L[3] / (L[1] / L[0]):.3f} (Bonnet and co-authors 0.314), net wealth {L[5] / L[3] / (L[2] / L[0]):.3f}")
    print(f"patience {key[0]:.4f} cost {key[1]:.3f} gap {key[2]:.3f} top {key[3]:.0f} | {len(ds)} of 10, weight {W:.4f}{'' if len(ds) == 10 else ' INCOMPLETE, do not read'}"
          f" | net wealth {nw:.3f} cash {cash:.3f} | little cash {m[0] + m[1]:.4f} ({cell[0]:.3f}, {cell[1]:.3f}), of which no wealth {m[0]:.4f}"
          f" | 12 months {m[2]:.4f} | fall {(f1 + f2) / 2:.4f} ({f1:.4f}, {f2:.4f}) | moving {m[3]:.4f} | none in second asset {m[7]:.4f}"
          f" | tops {m[5]:.1e} {m[6]:.1e} | floor outlay {m[4]:.6f} against {ds[0]['outlay21'][0]:.6f} | largest stall {max(d['stalled'][0] for d in ds):.1e}")
