"""Cash and net wealth by age and labour status, French households not retired, HFCS 2021 (paper/sage_v3_two_assets.md, Section 15).

    HFCS_DIR=/Volumes/Store/hfcs_secure python3 hfcs_age.py       aggregates only, printed; cells under 30 households are suppressed

Age, education and labour status are the reference person's. Cash includes saving accounts. Means over the implicates."""
import os
import numpy as np
import hfcs_moments as hm

d = hm.find_wave_dirs(hm.HFCS_DIR)["2021"]
raw, reps = hm.load_wave(d, ["FR"], 2, lambda s: None, di_dir=os.path.join(hm.HFCS_DIR, hm.DI_DIR.format(year="2021")))
df = hm.tidy_names(raw, []).reset_index(drop=True); hm.build_A_wealth_income(df)
df = df[df["lab_rp"].isin([1, 2, 3, 5])].reset_index(drop=True)
df["age"] = df["age_rp"].where(df["age_rp"].notna(), df["age_rp_b"]); age, edu, nw = "age", "edu_rp", "networth"
def q50(x, w): o = np.argsort(x); c = np.cumsum(w[o]); return x[o][np.searchsorted(c, c[-1] / 2)]
def line(name, sel):
    out = []
    for m in sorted(df["implicate"].unique()):
        s = df[(df["implicate"] == m) & sel]; a = df[df["implicate"] == m]; w = s["weight"].values
        if len(s) < 30: print(f"{name:38s} suppressed"); return
        out.append((w.sum() / a["weight"].sum(), np.average(s["liq_broad"], weights=w), q50(s["liq_broad"].values, w), np.average(s[nw], weights=w), q50(s[nw].values, w), len(s)))
    o = np.mean(out, 0); print(f"{name:38s} share {o[0]:.4f} | cash mean {o[1]:8.0f} median {o[2]:7.0f} | net wealth mean {o[3]:8.0f} median {o[4]:8.0f} | n {min(x[5] for x in out)}")
A = df[age].astype(float); T = df[edu].astype(float) >= 5; L = df["lab_rp"]; W = L.isin([1, 2]); U = L == 3
line("all", A > 0); line("in work", W); line("unemployed", U)
B = [(15, 25), (25, 30), (30, 35), (35, 40), (40, 45), (45, 50), (50, 55), (55, 60), (60, 75)]
for lo, hi in B: line(f"in work, {lo} to {hi - 1}", W & (A >= lo) & (A < hi))
for lo, hi in [(15, 30), (30, 35), (35, 40), (40, 50), (50, 75)]:
    for t in (False, True): line(f"in work, {lo} to {hi - 1}, {'tertiary' if t else 'below'}", W & (A >= lo) & (A < hi) & (T == t))
for lo, hi in [(15, 35), (35, 50), (50, 75)]: line(f"unemployed, {lo} to {hi - 1}", U & (A >= lo) & (A < hi))
for cut in (30, 35, 40): line(f"all, under {cut}", A < cut); line(f"all, {cut} and over", A >= cut)
