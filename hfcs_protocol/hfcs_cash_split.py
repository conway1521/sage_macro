"""Saving accounts in the cash of French households not retired, HFCS 2021, for the return on cash (paper/sage_v3_two_assets.md).

    HFCS_DIR=/Volumes/Store/hfcs_secure python3 hfcs_cash_split.py       aggregates only, printed

Loads through hfcs_moments.py. The main figure, chosen before it was seen, is the middle fifth by cash, since median cash is
the moment the model matches. Shares are of weighted sums, by implicate and then averaged (Rubin standard error)."""
import os
import numpy as np
import hfcs_moments as hm

NREP = 100
d = hm.find_wave_dirs(hm.HFCS_DIR)["2021"]
raw, reps = hm.load_wave(d, ["FR"], NREP, lambda s: None, di_dir=os.path.join(hm.HFCS_DIR, hm.DI_DIR.format(year="2021")))
df = hm.tidy_names(raw, []).reset_index(drop=True); hm.build_A_wealth_income(df)
df = df[df["lab_rp"].isin([1, 2, 3, 5])].reset_index(drop=True)
R = reps.rename(columns={hm.VARS["hid"][0][0]: "hid"}).set_index("hid"); rc = [c for c in R.columns if c.startswith(hm.REPLICATE_PREFIX)]
sec = hm.amt(df, "funds") + hm.amt(df, "bonds") + hm.amt(df, "shares")
df["si"], df["sa"], df["se"] = hm.amt(df, "sight"), hm.amt(df, "saving"), sec
out = {}
for m in sorted(df["implicate"].unique()):
    s = df[df["implicate"] == m].sort_values("liq_broad"); w = s["weight"].fillna(0.0).values
    W = np.column_stack([w, R.reindex(s["hid"].values)[rc].fillna(0.0).values]); rank = (np.cumsum(w) - w / 2) / w.sum()
    cells = {f"fifth {k + 1} by cash": (rank >= k / 5) & (rank < (k + 1) / 5) for k in range(5)}; cells["all not retired"] = np.ones(len(s), bool)
    for name, c in cells.items():
        a, b, e = (((s[v].values * c)[:, None] * W).sum(0) for v in ("si", "sa", "se"))
        out.setdefault(name, []).append((b / (a + b), e / (a + b + e), int(c.sum())))
for name, v in out.items():
    n = min(x[2] for x in v); assert n >= 30
    (x, sx), (y, sy) = (hm.rubin_combine([z[i] for z in v]) for i in (0, 1))
    print(f"{name:18s} saving accounts in deposits {x:.3f} ({sx:.3f}) | securities in all cash {y:.3f} ({sy:.3f}) | households {n}")
