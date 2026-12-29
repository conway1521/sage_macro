---
title: "SAGE, version 2.1: why spending falls too much after a job loss"
subtitle: "Robustness check for France with G alone. The published calibration is unchanged"
author: "Alessandro Conway"
date: "December 2026"
geometry: margin=2.5cm
fontsize: 11pt
linestretch: 1.15
---

**Result.** In version 2.1, spending in France falls by 16.7 per cent over the first six months out of work, against 11.3 per cent in French bank accounts (Bonnet and co-authors 2024). The excess comes mainly from fear of long joblessness and not from the income lost in those months. Better data on exits from joblessness bring the fall to between 14.6 and 16.6 per cent, depending on the survey used. I had set 14.0 as the level it had to reach, and no version reaches it. Version 2.1 therefore stays as it is, and this miss remains one of its limits.

# 1. What was measured

All figures are for France with G alone, with saving accounts counted as cash. The fall is the mean of the first two quarters for households still in insured unemployment, against their own last quarter in work.

The diagnosis sets each household that loses its job beside an identical one that keeps it, which gives almost the same fall for version 2.1 (16.8). I then switched off one feature at a time, with nothing refitted.

| Version of the model | Fall in spending, per cent | Cut per euro of income lost |
|---|---|---|
| Version 2.1 | 16.8 | 0.69 |
| Nobody moves from unemployment to inactivity | 10.2 | 0.42 |
| No drop in benefits after two years or in inactivity | 9.6 | 0.40 |
| Both | 8.9 | 0.37 |
| French bank accounts | 11.3 | 0.34 to 0.36 |

The second and third rows are tests and not realistic settings, since some of the unemployed do leave the labour force and benefits do run out. They show that the prospect of long joblessness on low income accounts for the excess.

# 2. Two corrections to the data

**Leaving inactivity.** Version 2.1 takes the rate at which the inactive return to work from persons aged 15 to 74, students and retired people included. It is 3.05 per cent a quarter. For ages 25 to 54, closer to the households in the model, Eurostat gives 8.0.

**Exits by education.** Version 2.1 gives both education groups the same exits from unemployment. I estimated them again by group, together with the flow into inactivity. The surveys disagree on how fast the unemployed return to work, so there are two sets. The main one follows the time people report being unemployed, as version 2.1 does. The other follows how many are in work a year later, which implies a slower return.

Patience was refitted each time to the share of households with little cash and its gap by education.

| France, G | Version 2.1 | Inactivity rate at 25 to 54 | and exits by education, main set | and exits by education, slower set | Evidence |
|---|---|---|---|---|---|
| Patience a year, tertiary | 0.957 | 0.967 | 0.967 | 0.967 | fitted |
| Little cash, share of households | 0.146 | 0.140 | 0.141 | 0.142 | 0.139 (target) |
| the same, gap by education | 0.137 | 0.150 | 0.151 | 0.152 | 0.137 (target) |
| Spent from a windfall in 12 months | 0.47 | 0.44 | 0.45 | 0.44 | 0.33 |
| **Fall in spending, six months, per cent** | **16.7** | **15.5** | **14.6** | **16.6** | **11.3** |

With the main set the fall is 8.4 per cent with tertiary education and 18.6 without it, so what remains of the excess is among households without a degree.

# 3. What it means for version 2.1

The first correction is sound in my view, and it lowers the fall by about a fifth of the gap to the evidence. The second lowers it further only if reported durations are preferred to outcomes a year later. I leave both out of the published calibration because they have been tested for one country and one configuration only.

For the results of version 2.1, the check supports the caution already stated in the model note. The model is likely to overstate the value of insurance against job loss, and more so for households without tertiary education. Dread of job loss was not part of this check.

Three limits apply. The labour force data describe persons and not main earners, for whom I found no published rates. The split between income lost and bad news rests on an approximation that is weak for some households, so I report no figure for it. The French comparison is one study, and I know of no equivalent for Germany or Italy.

# 4. How to reproduce it

The diagnosis is `probe_v3_loss_channels.jl` and the refits are `v3_refit_inactive.jl` with `v3_exits.jl`, all in `SAGE_Bewley/scripts`. The data scripts are `inactive_exit_prime_age.py` and `exits_by_education.py` in `data/labour`. They lie over version 2.1 and change none of its files. The code runs on GitHub with the `probe` workflow.

| Result | Run |
|---|---|
| Version 2.1, six-month fall | 52441225614 |
| Diagnosis, four versions | 52462369641, 52462370052, 52462370069, 52462370244 |
| Version 2.1's own rate, as a control | 52473103881 |
| Inactivity rate at 25 to 54, fit and fall | 52473111573, 52473123322 |
| Exits by education, main set, fit and fall | 52476487564, 52483848556 |
| Exits by education, slower set, fit and fall | 52476498994, 52483852830 |

The control gives back version 2.1's figures.

# References

Bonnet, O., Le Grand, F., Olivia, T., Ragot, X. and Wilner, L. (2024). The consumption response to unemployment: evidence from French bank account data. *INSEE Documents de travail* 2024-23.

Eurostat. Labour market flows and labour force survey: `lfsi_long_q`, `lfsi_long_e06`, `lfsi_long_a`, `lfsa_ugad`, `lfst_r_lfu2ltu`, `lfst_r_lfu3pers`. EU-SILC: `ilc_lvhl30`.

This paper uses data from the Eurosystem Household Finance and Consumption Survey.
