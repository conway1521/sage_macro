"""
hfcs_housing.py: the HFCS 2021 tables of the version 3 scoping note, section 5
(paper/sage_v3_scope.md), for France, Germany and Italy.

It loads, estimates and writes through hfcs_moments.py, which is not changed:
same weights, implicates, replicate weights, suppression under 30 households
and guarded writer. Aggregates only.

    HFCS_DIR=/Volumes/Store/hfcs_secure python3 hfcs_housing.py OUTDIR
    python3 hfcs_housing.py --selftest        (synthetic data, no HFCS needed)

Cash:  broad   sight and saving accounts, funds, bonds, shares, less overdrafts and card debt
       narrow  the same without saving accounts (Kaplan, Violante and Weidner 2014)
Hand-to-mouth: cash at most one week of labour and transfer income (hfcs_moments.py's model rule).
Owner: holds a main residence. With a loan: a mortgage on the main residence (DL1110).
"""
import argparse
import os
import sys
import tempfile

import numpy as np
import pandas as pd

import hfcs_moments as hm

WAVE = "2021"
hm.VARS["mortgage_hmr"] = (["DL1110"], "D", hm.C)        # mortgages on the main residence
hm.VARS["units"] = (["DH0002"], "D", hm.C)               # consumption units, modified OECD scale (catalogue 2021, p. 162)


def bands(age, edges, labels):
    out = pd.Series(index=age.index, dtype=object)
    for lo, hi, lab in zip(edges[:-1], edges[1:], labels):
        out[(age >= lo) & (age < hi)] = lab
    return out


def build(df):
    """Add the moments' columns and the groups. Returns (quantile moments, {group variable: column})."""
    hm.build_A_wealth_income(df)
    amt, share, ratio = hm.amt, hm.add_share, hm.add_ratio
    df.drop(columns=[c for c in df.columns if c.startswith(("N__", "D__"))], inplace=True)
    df["one"] = 1.0
    age = df["age_rp"].where(df["age_rp"].notna(), df["age_rp_b"])
    edu = df["edu_rp"].map({1: "below tertiary", 2: "below tertiary", 3: "below tertiary", 5: "tertiary"})
    nr = df["lab_rp"].isin([1, 2, 3, 5])
    owner = amt(df, "hmr") > 0
    loan = owner & (amt(df, "mortgage_hmr") > 0)
    share(df, "own", owner)
    share(df, "own_with_loan", loan)
    share(df, "retired", ~nr)
    week = df["inc_kvw"].clip(lower=0) / hm.MODEL_WEEKS
    for lab in ("broad", "narrow"):
        liq, ill = ("liq_broad", "illiq_broad") if lab == "broad" else ("liq_kvw", "illiq_kvw")
        htm = df[liq] <= week
        share(df, f"htm_{lab}", htm)
        share(df, f"htm_{lab}_owner", htm & owner)                # shares of ALL households in the cell
        share(df, f"htm_{lab}_owner_loan", htm & loan)
        share(df, f"htm_{lab}_owner_outright", htm & owner & ~loan)
        share(df, f"htm_{lab}_tenant", htm & ~owner)
        share(df, f"htm_{lab}_poor", htm & (df[ill] <= 0))
        share(df, f"htm_{lab}_wealthy", htm & (df[ill] > 0))
        share(df, f"owner_share_of_htm_{lab}", owner, htm)
        share(df, f"htm_{lab}_among_owners", htm, owner)
        share(df, f"htm_{lab}_among_owners_loan", htm, loan)
    ratio(df, "mean_disposable_income", df["inc_dispo"], df["one"])
    ratio(df, "mean_household_size", df["hsize"], df["one"])
    ratio(df, "mean_consumption_units", df["units"], df["one"])
    gross = amt(df, "sight") + amt(df, "saving") + amt(df, "funds") + amt(df, "bonds") + amt(df, "shares")
    ratio(df, "cash_share_current", amt(df, "sight"), gross)
    ratio(df, "cash_share_saving", amt(df, "saving"), gross)
    ratio(df, "cash_share_securities", amt(df, "funds") + amt(df, "bonds") + amt(df, "shares"), gross)
    df["cash_home"] = df["liq_broad"] + amt(df, "hmr") - amt(df, "mortgage_hmr")
    pos = df["inc_dispo"] > 0
    inc = df["inc_dispo"].where(pos)
    df["cash_home_y"] = df["cash_home"] / inc
    df["cash_y"] = df["liq_broad"] / inc
    df["home_y"] = (amt(df, "hmr") / inc).where(owner)
    df["ltv"] = (amt(df, "mortgage_hmr") / df["hmr"]).where(loan)
    df["loan_y"] = (amt(df, "mortgage_hmr") / inc).where(loan)
    quant = [("median_disposable_income", "median", "inc_dispo", None), ("median_cash_home", "median", "cash_home", None),
             ("median_cash_home_over_median_income", "ratio_of_medians", "cash_home", "inc_dispo"),
             ("p25_cash_home_over_median_income", "p25_over_median", "cash_home", "inc_dispo")]
    for nm, col in (("cash_home_over_income", "cash_home_y"), ("cash_over_income", "cash_y"), ("home_value_over_income_owners", "home_y"),
                    ("loan_over_home_value", "ltv"), ("loan_over_income", "loan_y")):
        quant += [(f"p{q}_{nm}", f"p{q}_over_median", col, "one") for q in (10, 25, 50, 75, 90)]
    a4 = bands(age, [25, 35, 45, 55, 65], ["25-34", "35-44", "45-54", "55-64"])
    a6 = bands(age, [25, 35, 45, 55, 65, 75, 200], ["25-34", "35-44", "45-54", "55-64", "65-74", "75+"])
    a5y = bands(age, list(range(25, 90, 5)) + [200], [f"{k}-{k + 4}" for k in range(25, 85, 5)] + ["85+"])
    ins = bands(age, [0, 25, 30, 40, 50, 60, 70, 80, 200], ["<25", "25-29", "30-39", "40-49", "50-59", "60-69", "70-79", "80+"])
    a2 = pd.Series(np.where(age < 45, "under 45", "45 and over"), index=df.index).where(age.notna())
    ten = pd.Series(np.where(loan, "owner with loan", np.where(owner, "owner without loan", "tenant")), index=df.index)
    allh = pd.Series("all", index=df.index)
    groups = {
        "all": allh, "nr": allh.where(nr), "edu": edu, "edu_nr": edu.where(nr), "age2_nr": a2.where(nr), "age4_nr": a4.where(nr),
        "under35": pd.Series("under 35", index=df.index).where(age < 35), "under35_nr": pd.Series("under 35", index=df.index).where(nr & (age < 35)),
        "tenure_nr": ten.where(nr), "tenure_edu_nr": (ten + ", " + edu).where(nr), "tenure_age2_nr": (ten + ", " + a2).where(nr),
        "tenure_edu_age4_nr": (ten + ", " + edu + ", " + a4).where(nr), "edu_age2_nr": (edu + ", " + a2).where(nr),
        "edu_age4_nr": (edu + ", " + a4).where(nr), "age6": a6, "edu_age6": edu + ", " + a6, "age5y": a5y, "edu_age5y": edu + ", " + a5y,
        "age_insee": ins, "entry": pd.Series("25-29", index=df.index).where((age >= 25) & (age < 30)),
        "entry_edu": (edu + ", 25-29").where((age >= 25) & (age < 30)),
        "around50": pd.Series("47-53", index=df.index).where((age >= 47) & (age <= 53)),
        "around75": pd.Series("72-78", index=df.index).where((age >= 72) & (age <= 78)),
        "age70s": pd.Series("70-79", index=df.index).where((age >= 70) & (age <= 79)),
    }
    for k, v in groups.items():
        df["g_" + k] = v
    return quant, list(groups)


# differences between two cells, with their own standard error (the replicates are shared, so covariance is kept)
CONTRASTS = [("edu_nr", "below tertiary", "tertiary"), ("age2_nr", "under 45", "45 and over")]


def estimate(df, reps, country, min_cell, log):
    quant, groups = build(df)
    names = [c[3:] for c in df.columns if c.startswith("N__")]
    rep_cols = [] if reps is None else [c for c in reps.columns if c.startswith(hm.REPLICATE_PREFIX)]
    R = None if reps is None else reps.set_index("hid")
    cells, imps = {}, sorted(df["implicate"].unique())
    for m in imps:
        sub = df[df["implicate"] == m]
        W = sub["weight"].fillna(0.0).values[:, None]
        if rep_cols:
            W = np.column_stack([W, R.reindex(sub["hid"].values)[rep_cols].fillna(0.0).values])
        for gv in groups:
            g = sub["g_" + gv]
            for lv in sorted(g.dropna().unique()):
                mask = (g == lv).values
                cells.setdefault((gv, lv), []).append(hm.estimate_cell(sub[mask], W[mask], names, quant))
    rows = []

    def add(name, gv, lv, vecs, n):
        value, se = hm.rubin_combine(vecs)
        sup = n < min_cell or len(vecs) < len(imps)
        note = f"suppressed: fewer than {min_cell} households" if sup else ("" if rep_cols else "no replicate weights: se is imputation variance only")
        rows.append(dict(moment=name, country=country, wave=WAVE, group_var=gv, group=lv, value=np.nan if sup else value, se=np.nan if sup else se,
                         n_unweighted=n if not sup else min(n, min_cell - 1), n_implicates=len(vecs), n_replicates=len(rep_cols), suppressed=sup, note=note))

    for (gv, lv), per in cells.items():
        for name in per[0]:
            add(name, gv, lv, [d[name][0] for d in per], min(d[name][1] for d in per) if len(per) == len(imps) else 0)
    for gv, a, b in CONTRASTS:
        A, B = cells.get((gv, a), []), cells.get((gv, b), [])
        for name in names:
            if A and len(A) == len(B):
                add(name, gv + "_difference", f"{a} less {b}", [x[name][0] - y[name][0] for x, y in zip(A, B)],
                    min(min(d[name][1] for d in A), min(d[name][1] for d in B)))
    log(f"  {country}: {len(rows)} cells, {sum(r['suppressed'] for r in rows)} suppressed")
    return rows


def run(hfcs_dir, outdir, nrep, min_cell, log=print):
    dirs = hm.find_wave_dirs(hfcs_dir)
    if WAVE not in dirs:
        raise FileNotFoundError(f"no {WAVE} folder under {hfcs_dir}")
    raw, reps = hm.load_wave(dirs[WAVE], hm.COUNTRIES, nrep, log, di_dir=os.path.join(hfcs_dir, hm.DI_DIR.format(year=WAVE)))
    ccol, rows = hm.VARS["country"][0][0], []
    for country in hm.COUNTRIES:
        notes = []
        df = hm.tidy_names(raw[raw[ccol] == country], notes).reset_index(drop=True)
        log(f"  {country}: " + ("; ".join(notes) or "every variable present"))
        if df["mortgage_hmr"].isna().all():
            raise ValueError(f"{country}: no mortgage on the main residence (DL1110); the split by loan would be wrong")
        log(f"  {country}: consumption units between 1 and household size for {((df['units'] >= 1) & (df['units'] <= df['hsize'])).mean():.3f} of rows, exact age for {df['age_rp'].notna().mean():.3f}")
        r = None if reps is None else reps[reps[ccol] == country].rename(columns={hm.VARS["hid"][0][0]: "hid"})
        rows += estimate(df, r, country, min_cell, log)
    table = pd.DataFrame(rows, columns=hm.ALLOWED_TABLES["hfcs_moments.csv"])
    log("written: " + hm.write_aggregate_table(table, outdir, "hfcs_moments.csv", min_cell))
    return table


def selftest():
    rng, bad = np.random.default_rng(20261228), []

    def check(name, ok):
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}")
        ok or bad.append(name)

    with tempfile.TemporaryDirectory(prefix="hfcs_housing_") as tmp:
        D, H, W = hm.synthetic_wave(rng, WAVE)
        D["DL1110"] = D["DL1100"]
        D["DH0002"] = 1 + 0.5 * (D["DH0001"] - 1)
        folder = os.path.join(tmp, "data", "HFCS_UDB_4_0_STATA")
        os.makedirs(folder)
        for nm, f in (("D", D), ("H", H), ("W", W)):
            f.to_csv(os.path.join(folder, nm + ".csv"), index=False)
        # disposable income, which the tables need: a share of gross income
        di = os.path.join(tmp, "data", WAVE, "Stata")
        os.makedirs(di)
        for m in range(1, 6):
            d = D[D["IM0100"] == m][["SA0100", "SA0010", "DI2000"]].rename(columns={"SA0100": "sa0100", "SA0010": "sa0010", "DI2000": "ddi2000"})
            d.assign(ddi2000=0.8 * d["ddi2000"]).to_stata(os.path.join(di, f"di{m}.dta"), write_index=False)
        t = run(os.path.join(tmp, "data"), os.path.join(tmp, "out"), 25, hm.MIN_CELL, log=lambda s: print("   ", s))
        get = lambda mo, gv, g, c="FR": t[(t.moment == mo) & (t.group_var == gv) & (t.group == g) & (t.country == c)].iloc[0]
        # an independent computation, straight from the synthetic files
        z = lambda s, k: s[k].fillna(0.0)
        wr = W[W["SA0100"] == "FR"].set_index("SA0010")
        rcols = [c for c in wr.columns if c.startswith("WR")]
        pts, reps, gaps, gapr, med = [], [], [], [], []
        for m in range(1, 6):
            s = D[(D["SA0100"] == "FR") & (D["IM0100"] == m)]
            cash = z(s, "DA21011") + z(s, "DA21012") + z(s, "DA2102") + z(s, "DA2103") + z(s, "DA2105") - z(s, "DL1210") - z(s, "DL1220")
            y = z(s, "DI1100") + z(s, "DI1200") + z(s, "DI1610") + z(s, "DI1620") + z(s, "DI1700")
            if getattr(hm, "KVW_INCOME_INCLUDES_PUBLIC_PENSIONS", False):
                y = y + z(s, "DI1510")
            hit = ((cash <= y / 52) & (z(s, "DA1110") > 0)).values.astype(float)
            nr = s["DHEMPH1"].isin([1, 2, 3, 5]).values
            low = nr & s["DHEDUH1"].isin([1, 2, 3]).values
            high = nr & (s["DHEDUH1"] == 5).values
            Wm = np.column_stack([s["HW0010"].values, wr.loc[s["SA0010"], rcols].values]).astype(float)
            f = lambda k: (Wm[k] * hit[k, None]).sum(0) / Wm[k].sum(0)
            pts.append(f(nr)[0]); reps.append(np.var(f(nr)[1:], ddof=1))
            g = f(low) - f(high); gaps.append(g[0]); gapr.append(np.var(g[1:], ddof=1))
            own = nr & (z(s, "DA1110") > 0).values & (s["DI2000"] > 0).values
            med.append(hm.weighted_quantile((z(s, "DA1110") / (0.8 * s["DI2000"])).values[own], Wm[own, 0], 0.5))
        rub = lambda p, r: np.sqrt(np.mean(r) + 1.2 * np.var(p, ddof=1))
        a = get("htm_broad_owner", "nr", "all")
        check(f"homeowners with little cash, estimate and standard error ({a.value:.4f}, {a.se:.4f})", abs(a.value - np.mean(pts)) < 1e-10 and abs(a.se - rub(pts, reps)) < 1e-10)
        a = get("htm_broad_owner", "edu_nr_difference", "below tertiary less tertiary")
        check("the gap by education and its standard error", abs(a.value - np.mean(gaps)) < 1e-10 and abs(a.se - rub(gaps, gapr)) < 1e-10)
        check("median home value over income among owners", abs(get("p50_home_value_over_income_owners", "nr", "all").value - np.mean(med)) < 1e-9)
        for lab in ("broad", "narrow"):
            v = lambda k: get(f"htm_{lab}{k}", "nr", "all").value
            check(f"{lab}: owners with and without a loan and tenants sum to the total, as do poor and wealthy",
                  abs(v("_owner_loan") + v("_owner_outright") + v("_tenant") - v("")) < 1e-12 and abs(v("_poor") + v("_wealthy") - v("")) < 1e-12)
        check("the three cash shares sum to one", abs(sum(get(f"cash_share_{k}", "all", "all").value for k in ("current", "saving", "securities")) - 1) < 1e-12)
        check("small cells exist, are suppressed, and nothing under 30 is published",
              t.suppressed.any() and t[t.suppressed].value.isna().all() and not ((t.n_unweighted < hm.MIN_CELL) & t.value.notna()).any())
        check("only the aggregate table is written", os.listdir(os.path.join(tmp, "out")) == ["hfcs_moments.csv"])
    print("SELF-TEST " + ("PASSED" if not bad else "FAILED"))
    return not bad


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir", nargs="?")
    ap.add_argument("--nrep", type=int, default=hm.DEFAULT_NREP)
    ap.add_argument("--selftest", action="store_true")
    o = ap.parse_args()
    if o.selftest:
        sys.exit(0 if selftest() else 1)
    if not o.outdir:
        ap.error("OUTDIR is required")
    run(hm.HFCS_DIR, o.outdir, o.nrep, hm.MIN_CELL)
