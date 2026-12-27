"""Gather what the notebook reads into one file, public/results.json: the model's results exported by
SAGE_Bewley/scripts/showcase_export.jl (notebook/results/*.json, from the workflow `showcase`), the aggregate HFCS
moments (data/hfcs_targets.csv), the checks (checks.csv) and the tables by place (results/places_*.csv). Standard library only.

    python3 notebook/build_results.py
"""
import csv, glob, json, os

here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, "..")
out = {"main": {}, "supply": {}, "time": {}, "data": {}, "places": {}, "participation": {}}
for f in sorted(glob.glob(os.path.join(here, "results", "*.json"))):
    kind = "supply" if f.endswith("_supply.json") else "time" if f.endswith("_time.json") else "main"
    d = json.load(open(f)); out[kind][f"{d['country']}_{d['config']}_at_{d['parameters']}"] = d

want = {("htm_model_narrow_total", "not_retired"), ("htm_model_broad_total", "not_retired"), ("liquid_broad_to_disposable_income_ratio_of_medians", "not_retired"), ("htm_model_narrow_total", "education_nr"), ("mpc_mean", "not_retired"), ("mpc_mean", "liquid_quintile"),
        ("liquid_kvw_to_disposable_income_ratio_of_medians", "not_retired"), ("liquid_kvw_to_disposable_income_ratio_of_medians", "education_nr")}
rows = csv.DictReader(l for l in open(os.path.join(root, "data", "hfcs_targets.csv")) if not l.startswith("#"))
for r in rows:
    liquid = r["group_var"] == "not_retired" and r["moment"].startswith(("liquid_kvw_p", "liquid_kvw_share_negative"))
    if r["wave"] == "2021" and ((r["moment"], r["group_var"]) in want or liquid):
        out["data"].setdefault(r["country"], []).append(dict(moment=r["moment"], group=r["group"], value=float(r["value"]), se=float(r["se"]), n=int(r["n_unweighted"])))

for r in csv.DictReader(l for l in open(os.path.join(root, "data", "country_labour_participation.csv")) if not l.startswith("#")):
    if r.get("code") in ("FR", "DE", "IT"):
        out["participation"][r["code"]] = {k: r[k] for k in ("part_low", "part_high")}

names = {"France": "FR", "Germany": "DE", "Italy": "IT"}
for cfg in ("GE", "GSE", "GSAE"):
    for r in csv.DictReader(open(os.path.join(root, "results", f"places_{cfg}.csv"))):
        for n, c in names.items():
            out["places"].setdefault(cfg, []).append(dict(country=c, measure=r["measure"], place=r["place"], value=float(r[n])))

out["scenarios"] = []
for r in csv.DictReader(l for l in open(os.path.join(root, "results", "scenarios_wellbeing.csv")) if not l.startswith("#")):
    out["scenarios"] += [dict(country=c, scenario=r["scenario"], term=r["term"], value=float(r[n])) for n, c in names.items()]

# the change in dread under the same scenarios, at the model's own fall in consumption on job loss (full) and with that
# fall shrunk to the one in French bank accounts (small): SAGE_Bewley/scripts/dread_rescaled_scenarios.jl
out["dread_sizes"] = []
for r in csv.DictReader(l for l in open(os.path.join(here, "dread_sizes.csv")) if not l.startswith("#")):
    out["dread_sizes"].append(dict(country=r["country"], scenario=r["scenario"], term=r["term"], full=float(r["full"]), small=float(r["small"])))

# the checks on the economic side: a wider definition of cash, and the fall on job loss measured as a French study does
out["checks"] = [dict(r, value=float(r["value"])) for r in csv.DictReader(l for l in open(os.path.join(here, "checks.csv")) if not l.startswith("#"))]

os.makedirs(os.path.join(here, "public"), exist_ok=True)
path = os.path.join(here, "public", "results.json")
json.dump(out, open(path, "w"), separators=(",", ":"))
print({k: len(v) for k, v in out.items()}, os.path.getsize(path), "bytes")
