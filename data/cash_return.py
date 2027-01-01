"""Real return on French cash, current and saving accounts together (paper/sage_v3_two_assets.md, Section 13).

    python3 data/cash_return.py

Rates: ECB MFI interest rates on households' overnight deposits and deposits at notice. Inflation: HICP, annual rate.
Yearly means 2003 to 2021, as for r_deposits_real in manual_inputs.csv. Weights: hfcs_protocol/hfcs_cash_split.py."""
import collections, csv, io, urllib.request
SHARE = {"middle fifth by cash (main)": 0.746, "all households not retired (check)": 0.804}
def yearly(key):
    u = f"https://data-api.ecb.europa.eu/service/data/{key}?format=csvdata&detail=dataonly"; d = collections.defaultdict(list)
    for r in csv.DictReader(io.TextIOWrapper(urllib.request.urlopen(u, timeout=60))):
        if r["OBS_VALUE"] not in ("", "NaN"): d[int(r["TIME_PERIOD"][:4])].append(float(r["OBS_VALUE"]))
    return {y: sum(v) / len(v) for y, v in d.items()}
now, notice, p = (yearly(k) for k in ("MIR/M.FR.B.L21.A.R.A.2250.EUR.N", "MIR/M.FR.B.L23.D.R.A.2250.EUR.N", "ICP/M.FR.N.000000.4.ANR"))
Y = range(2003, 2022); real = lambda q: sum((1 + q[y] / 100) / (1 + p[y] / 100) for y in Y) / len(Y)
print(f"gross real return: overnight {real(now):.4f}, at notice {real(notice):.4f}")
for k, s in SHARE.items(): print(f"{k}: saving accounts {s:.3f} of deposits, return {(1 - s) * real(now) + s * real(notice):.4f}")
