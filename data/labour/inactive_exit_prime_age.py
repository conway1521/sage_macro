"""Version 3: the quarterly rate from inactivity to work at ages 25 to 54, France.

Version 2.1 uses Eurostat's lfsi_long_q, which covers ages 15 to 74 and so counts retirees and students. The model's unit is
the household's main earner of working age. Eurostat's lfsi_long_e06 gives the same transition by age (annual averages of
quarterly transitions, estimated probabilities, in whole per cent, "statistics under development"). The years are those of
duration_flows.py: 2015 to 2019 and 2022 to 2024. No split by age is published for the rate from inactivity to unemployment,
which stays at version 2.1's.

    python3 data/labour/inactive_exit_prime_age.py
"""
import json, os, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
YEARS = [2015, 2016, 2017, 2018, 2019, 2022, 2023, 2024]
URL = ("https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/lfsi_long_e06?format=JSON&geo=FR&sex=T"
       "&wstatus=TOTAL&age={}&" + "&".join(f"time={y}" for y in YEARS))
with open(os.path.join(HERE, "inactive_exit_prime_age.csv"), "w") as f:
    f.write("# Eurostat lfsi_long_e06, inactivity to employment, per cent a quarter; script data/labour/inactive_exit_prime_age.py\n")
    f.write("country,age,year,value\n")
    for age in ("Y15-74", "Y25-54"):
        d = json.loads(subprocess.run(["curl", "-s", "-m", "40", URL.format(age)], check=True, capture_output=True).stdout)
        assert all(n == 1 for k, n in zip(d["id"], d["size"]) if k != "time"), d["size"]
        ix = d["dimension"]["time"]["category"]["index"]
        v = [d["value"][str(ix[str(y)])] for y in YEARS]
        for y, x in zip(YEARS, v): f.write(f"FR,{age},{y},{x}\n")
        f.write(f"FR,{age},mean,{sum(v) / len(v):.4f}\n"); print(age, v, sum(v) / len(v))
