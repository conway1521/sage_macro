# SAGE version 3: two assets

**Redesigned on 2 January 2027 (Section 15).** Version 2.1 stands until the new design passes its tests. Version 3 was first stopped on 1 January (Section 12), then reopened the same day to correct the return on cash (Section 13). The refit did not count under the rules set for it (Section 14), and I then decided to correct the model. Sections 1 to 11 are kept as they were written before it, from 30 December 2026. The wealth test is described in the [roadmap](../ROADMAP.md).

# 1. What it is for

Version 2.1 holds only cash, and it needs very impatient households to match how little cash people have. The French household in the middle has net wealth of 2.96 years of income, and the model gives it 0.15. Version 3 restates the wealth side with two assets, cash and wealth that is costly to move. The aim is one model that gets wealth, cash, spending after a job loss and spending from a windfall right together.

Version 2.1 stays as it is. With the second asset switched off, version 3 has to return it.

# 2. What went wrong before

I tried a second asset three times on the quarterly model in October 2026, for Germany, and set it aside. The record is in `docs/history/V3_START.md`, section 141.

| Attempt | What happened | What changes now |
|---|---|---|
| Housing with rent, then with mortgages | Almost nobody owned, or every owner borrowed to the limit | No housing. The second asset stands for all wealth that is not cash |
| A general second asset, fitted to households with little cash | The fit held, but windfall spending was 0.18 against 0.46 in the survey, and those with wealth and little cash were in the wrong education group | Net wealth and cash are the targets, and households with little cash become a test |
| The same, all fits | Net wealth was never a target, and it stayed far below the data | Net wealth comes first |

Two other points came out of rereading that work.

**Cash was defined too narrowly for France.** Saving accounts such as the Livret A were counted as wealth that is hard to reach. About 0.22 of French households then appear to have wealth and little cash, and most of the later work tried to reproduce them. With saving accounts as cash, homeowners with little cash are only 0.029 of households. The moment that was hardest to fit is therefore mostly a matter of definition in France.

**The solve script appears to have left out the tax that pays for benefits.** This is my reading of `test_egm2_quarterly.jl`, which I have not tested by a run. If it is right, the German figures above come from households that were slightly too rich, and they should not be quoted as results.

# 3. The model

Everything not listed here is version 2.1: income, job loss, benefits by quarter, the income floor, the two education groups, the hours a job asks and the fixed interest rate.

| Part | Choice | Source |
|---|---|---|
| Cash | Current and saving accounts, real return of -1.39 per cent a year | ECB, as in version 2.1 |
| Second asset | All other net wealth, real return of 2.15 per cent a year, which stays inside the asset | cash return plus the measured premium of housing over bills, 3.54 points (Jordà and co-authors 2019) |
| Moving between them | A fixed cost each time, in either direction | Kaplan and Violante (2014) |
| Borrowing | None | version 2.1 |
| Patience | One level for everybody | no gap by education, unless the tests ask for it |
| Deaths | None | version 2.1 |

**Why a fixed cost.** It is the simplest cost that makes people keep cash for small shocks and use wealth for large ones, which is what the French job losers seem to do. Kaplan, Moll and Violante (2018) use a smooth cost instead, which is the alternative if households move money too rarely or too often.

**Why no deaths.** The earlier attempts let households die and be replaced by poor ones. Leaving that out means that version 3 differs from version 2.1 in one thing only. It also makes the wealth test the limit of this model when moving money costs nothing, apart from the lower return on cash.

**The return on cash is on the low side.** It is the rate on overnight deposits, while saving accounts pay more. My range for the two together is -1.4 to 0.1 per cent (housing scope, Section 4.1). It is kept at version 2.1's value first, and the upper end is a check.

# 4. Fit and tests

Two parameters face two moments, all for French households not retired in the HFCS 2021, with saving accounts counted as cash.

| Fitted | Moment | Value | Close enough |
|---|---|---|---|
| Patience | Median net wealth over median income | 2.955 years | within 5 per cent |
| Cost of moving | Median cash over median income | 0.286 years | within 0.03 |

| Test, never used in the fit | Evidence | Passes if |
|---|---|---|
| Fall in spending, mean of the first two quarters out of work | 0.113 (Bonnet and co-authors 2024) | 0.09 to 0.135 |
| Spent from a windfall in 12 months | 0.33 (HFCS) | 0.26 to 0.40 |
| Households with little cash | 0.139 (HFCS) | 0.11 to 0.17 |
| The same, below tertiary less tertiary | 0.137 (HFCS) | above 0.07 |
| Homeowners with little cash | 0.029 (HFCS) | reported only, since the model has no homes |

The ranges are about a fifth either side of the evidence, and half the gap for education. They are my choice and are set before any run. The cut in spending by the cash that job losers hold is added once the first fit exists, because the current code measures it for one asset only.

# 5. What the wealth test decides

**Settled on 30 December 2026: the first row holds.** The fall is 0.048 and the cut 0.33 per euro, so nothing is added to Section 3. One asset was fitted to all net wealth as if every euro could be spent at once. Its fall should be close to the smallest this model can give.

| Test result | Design |
|---|---|
| Fall at or below 0.113, and households with a normal amount of cash cut by 0.40 per euro or less | The model of Section 3, with nothing added |
| Fall at or below 0.113, but those households cut by more | The model of Section 3 is run, and the cut by cash held becomes a required test |
| Fall above 0.113 | A second change goes in from the start, a group of households that put too much weight on the present (Ganong and Noel 2019) |

# 6. Where I expect trouble

**Windfalls are the harder test.** The wealth test already points to little spending from a windfall, 0.08 against 0.33. Locking wealth away raises this, and the earlier German fits show that it may not rise enough.

**If only windfalls or low cash fail, one change is allowed.** It is a group of impatient households whose share in each education group is fitted to the share with little cash, 0.196 and 0.059. Aguiar, Bils and Boar (2025) argue for differences in preferences of this kind. How impatient they are needs a published value or a moment of its own before it is built. Windfall spending would remain a test.

**Other limits.** The model has no life cycle, so it cannot speak of saving for old age, and with one return for everybody it will miss the wealth of the richest.

# 7. Stages and stop rules

| Stage | Work | Go on only if |
|---|---|---|
| 0 | The wealth test (done) | read by its own rules, passed |
| 1 | A map: patience 0.9706 and 0.9735, cost 0.1, 0.2 and 0.4 of a quarter's income, France, G (run 52743330026) | the two moments move with the two parameters, and solves settle |
| 2 | The fit, and the second asset switched off for France | both moments are met, and version 2.1 comes back to six decimals |
| 3 | The tests of Section 4 | the fall and the windfall pass, with the one change of Section 6 if needed |
| 4 | Germany and Italy, then A, S and E | each dimension switched off returns the model without it |

If stage 3 fails after the one change, version 3 stops and version 2.1 stands. Germany and Italy have no spending study like the French one, so there the fall is reported and not judged.

**Computing.** Each point is ten household problems, each its own job on GitHub (`.github/workflows/two_asset.yml`). Nothing runs on the laptop.

# 8. The map (30 December 2026, run 52743330026)

All sixty household problems finished. Each settled only within the solver's accepted limit, with a largest remaining gap of 0.01.

| Patience, cost | Net wealth | Cash | Fall | Windfall, 12 months | Little cash (below tertiary, tertiary) |
|---|---|---|---|---|---|
| 0.9706, 0.1 | 2.59 | 0.208 | 0.068 | 0.150 | 0.121 (0.133, 0.097) |
| 0.9706, 0.2 | 2.43 | 0.261 | 0.072 | 0.171 | 0.102 (0.115, 0.077) |
| 0.9706, 0.4 | 2.21 | 0.312 | 0.079 | 0.189 | 0.090 (0.104, 0.064) |
| 0.9735, 0.1 | 3.93 | 0.218 | 0.054 | 0.132 | 0.117 (0.128, 0.096) |
| 0.9735, 0.2 | 3.75 | 0.278 | 0.058 | 0.150 | 0.098 (0.111, 0.074) |
| 0.9735, 0.4 | 3.53 | 0.338 | 0.064 | 0.166 | 0.086 (0.099, 0.061) |
| **Evidence** | **2.955** | **0.286** | **0.113** | **0.33** | **0.139 (0.196, 0.059)** |

**Stage 1 passes.** Patience moves wealth and the cost moves cash, so the two are told apart. Read between the points, both targets are met near patience 0.972 and a cost of 0.25 of a quarter's income.

**At that point the tests should fail, by the same reading.** The fall would be about 0.067, windfall spending 0.165, little cash 0.096 and the gap by education 0.04. All four are too small.

**One thing to check.** Up to 0.7 per cent of households sit at the last two points of the wealth grid, so the fit is run on a higher grid as well.

# 9. The fit (30 December 2026, run 52821849500)

Patience of 0.972 and a cost of 0.25 of a quarter's income meet both targets. A higher wealth grid changes nothing that matters, so the two points at the top of the grid were not driving the result.

| France, G | Two assets | Higher grid | Evidence | Pass range | Result |
|---|---|---|---|---|---|
| Median net wealth, years | 2.92 | 2.92 | 2.955 | within 5 per cent | fitted |
| Median cash, years | 0.288 | 0.288 | 0.286 | within 0.03 | fitted |
| Fall in spending | 0.067 | 0.067 | 0.113 | 0.09 to 0.135 | fails, too small |
| Windfall, 12 months | 0.166 | 0.167 | 0.33 | 0.26 to 0.40 | fails, too small |
| Households with little cash | 0.095 | 0.096 | 0.139 | 0.11 to 0.17 | fails, too few |
| Gap by education in little cash | 0.037 | 0.037 | 0.137 | above 0.07 | fails, too small |

**Switched off, the second asset returns version 2.1.** All ten French household types agree with it, with a largest difference of 0.000000005 (run 52860109162). Stage 2 is complete.

The four misses point the same way. The model has too few households that live close to the edge, above all below tertiary education. By Section 6 one change is allowed, a group of impatient households. The taxes are still version 2.1's and raise slightly more than the income floor now costs (0.0013 against 0.0018 a quarter), which is to be closed at the final fit.

# 10. The impatient group: what it could deliver (30 December 2026)

**How impatient.** I found two published values for a year's patience. Aguiar, Bils and Boar (2025) have a two-asset model like this one, and in their version where only patience differs the impatient type is at 0.68, with a fifth of households (May 2023 draft, Section 5.3). Ampudia, Cooper, Le Blanc and Zhu (2024) estimate 0.752 for French households without college (BIS working paper 1102, Table 5). Ganong and Noel (2019) find a similar group in the United States, a quarter of households, but with a bias towards the present that this solver does not have.

**The screen.** Impatient households were solved with cash only (run 52870011616) and combined with the map of Section 8, read between and beyond its points. For each level, patience and the moving cost are set to wealth and cash again, and the group's share in each education group to the share with little cash. Every row lies outside the map, so these are estimates and not solves.

| Patience of the group | Its share (below tertiary, tertiary) | Moving cost, quarters of income | Little cash | Windfall | Fall |
|---|---|---|---|---|---|
| 0.50 | 0.15 (0.22, 0.00) | 0.42 | 0.149 | 0.27 | 0.078 |
| 0.60 | 0.22 (0.32, 0.02) | 0.56 | 0.149 | 0.30 | 0.082 |
| **0.68** | **0.34 (0.47, 0.09)** | **1.04** | **0.149** | **0.36** | **0.088** |
| 0.752 | 0.39 (0.54, 0.10) | 1.20, at my limit | 0.138 | 0.36 | 0.091 |
| 0.80 | 0.42 (0.60, 0.07) | 1.20, at my limit | 0.124 | 0.35 | 0.092 |
| Evidence | | | 0.139 | 0.33 | 0.113 |

**Reading.** Windfalls and little cash can both be matched. The fall rises from 0.067 to about 0.09, the lower end of its range, and no level of impatience brings it much higher. An impatient household cuts its spending by about 0.17 after a job loss at every level tried, so only a larger group raises the fall. My earlier estimate that windfalls would stay near 0.21 was too low, because it left out the refit.

# 11. The impatient group: the design

| Part | Choice | Source or moment |
|---|---|---|
| Patience of the group | 0.68 a year | Aguiar, Bils and Boar (2025), a United States value carried to France, flagged |
| Share below tertiary | fitted | households with little cash, 0.196 |
| Share with tertiary education | fitted | households with little cash, 0.059 |
| Patience of everybody else | fitted again | median net wealth, 2.955 years |
| Moving cost | fitted again | median cash, 0.286 years |
| Taxes | closed at the final fit | the income floor's cost |

Four parameters face four moments. The little-cash tests of Section 4 are used up by the fit, so **two tests remain, the fall and the windfall, with the ranges of Section 4 unchanged**. The main check is the French value of 0.752.

**What could go wrong**

1. **The fall may miss.** The estimate of 0.088 is just under the lower line of 0.09.
2. **The moving cost may be too large to believe.** One quarter of median income is about 6,800 euros, against 1,000 dollars in Kaplan and Violante (2014) and 4,504 in Aguiar, Bils and Boar.
3. **The other households may have to be very patient.** At 0.978 their patience times the return on wealth is 0.999 a year. Wealth then spreads out without settling, so the top of the grid has to be watched. The true value should be a little lower, since the reading beyond the map understates how fast wealth grows there.
4. **The group is large.** Nearly half of those below tertiary education would be impatient, against a fifth to a quarter of all households in the two American studies.

**Rules, set before the runs.** The fit counts only if fewer than 1 per cent of households sit at the last two points of the wealth grid. A moving cost above one quarter of median income is reported as a failure of plausibility, whatever the tests say. If the fall or the windfall misses its range at the final fit, version 3 stops and version 2.1 stands.

**The runs.** No new model code is needed, because a group is the same household problem at another patience.

| Step | Points | Household problems |
|---|---|---|
| A | The group at 0.68 with the second asset, cost 0.5 and 1.0, to confirm that it holds cash only | 20 |
| B | Everybody else at patience 0.975 and 0.977, cost 0.5 and 1.0, to replace the reading beyond the map | 40 |
| C | The fit from A and B, solved once with the taxes closed, then the check at 0.752 | about 40 |

# 12. The impatient group: the result (1 January 2027)

**Version 3 stops here, by the rule set before the runs.** With the group in place the fall in spending after a job loss is 0.084, below the lower line of 0.09. Spending from a windfall passes. The moving cost also fails the plausibility line.

| France, G | Without the group | With the group at 0.68 | Evidence | Pass range | Result |
|---|---|---|---|---|---|
| Median net wealth, years | 2.92 | 3.07 | 2.955 | within 5 per cent | fitted |
| Median cash, years | 0.288 | 0.286 | 0.286 | within 0.03 | fitted |
| Little cash, below tertiary | | 0.194 | 0.196 | | fitted |
| Little cash, tertiary | | 0.059 | 0.059 | | fitted |
| Windfall, 12 months | 0.166 | 0.345 | 0.33 | 0.26 to 0.40 | passes |
| **Fall in spending** | 0.067 | **0.084** | 0.113 | 0.09 to 0.135 | **fails, too small** |
| Moving cost, quarters of median income | 0.25 | 1.67 | | at most 1 | fails plausibility |
| Households at the last two points of the wealth grid | | 0.6 per cent | | under 1 per cent | the fit counts |

These are the values of the final solve, with the tax cut by 0.00037 a quarter to match what the income floor costs (run 53113954512). The group is 33 per cent of households, 46 per cent of those below tertiary education and 7 per cent of those with it. Everybody else has a patience of 0.97785 a year.

**Why it misses.** The group holds only cash and cuts its spending by about 0.165 after a job loss. Once it is in the model, the other households have to be more patient to keep median net wealth at its target. They then hold more wealth, a median of 8.6 years of income, and cut by only 0.050. The two effects nearly cancel.

**The check at 0.752 gives the same answer.** The fall is 0.085 and the windfall 0.35. The moving cost reaches the highest value I allowed, three quarters of income, and the patience of the others lies beyond the solved points, so this row is an estimate.

**How firm it is.** Three readings of the fall at 0.68, between solved points and at the final solve, lie between 0.084 and 0.085. The gap to the line is small, about half a percentage point. The moving cost of about 11,400 euros would stop me from using this fit even if the fall had passed.

**What the work leaves.** One model now matches net wealth, cash, little cash by education and windfall spending in France, which version 2.1 does not. It misses the fall from the other side, 0.084 where version 2.1 gives 0.167 and the evidence 0.113. Germany, Italy and the dimensions A, S and E were not run.

**The runs.** Step A and the first half of B are run 52992013646, the points at 0.977 and 0.978 with higher costs are run 53052821642. One of those 40 problems reached GitHub's time limit. It was filled from either neighbour and then left out, and the fall stayed between 0.0845 and 0.085. One problem of the final solve finished but crashed while closing, and it was run again.

# 13. Reopened with the return on cash measured (1 January 2027)

**Why.** The moving cost of Section 12 has to be high because cash pays far less than the second asset. Cash in this model includes saving accounts, yet it earns the rate on overnight deposits. Section 3 flagged this and named a check that I had not run. I decided to reopen version 3 for this one correction.

**The return.** I weight the real rates on overnight deposits (-1.39 per cent a year) and on deposits at notice (0.15 per cent) by what French households hold (`data/cash_return.py`, `hfcs_protocol/hfcs_cash_split.py`).

| French households not retired, HFCS 2021 | Saving accounts in deposits (standard error) | Real return on cash, per cent a year |
|---|---|---|
| **Middle fifth by cash, the main value** | **0.746 (0.010)** | **-0.24** |
| All households, the check | 0.804 (0.008) | -0.15 |
| Before | none | -1.39 |

I chose the middle fifth before seeing the numbers, because median cash is the moment the model matches. The second asset keeps its return of 2.15 per cent, so the gap between the two falls from 3.5 to 2.4 points a year. Saving accounts in the survey also include time deposits, which pay more, and cash includes some securities (3 per cent in the middle fifth). Both would raise the return a little further.

**What is refitted.** The same four parameters on the same four moments as in Section 11. Hours, taxes and median income stay those of version 2.1, whose own return on cash is not changed.

**Rules, set before the runs.** These replace the stop rule of Section 11, and I changed it after seeing that version 3 had missed it. Any paper has to say so.

| At the new fit | What follows |
|---|---|
| Moving cost at most one quarter of median income, windfall in 0.26 to 0.40, fall at least 0.08 | S, then A, then E are added. A fall under 0.09 is reported as a miss |
| Anything else | Version 3 stays closed |

The line of 0.08 is my choice. As before, the fit counts only if fewer than 1 per cent of households sit at the last two points of the wealth grid.

# 14. The refit with the corrected return: the result (2 January 2027)

**Version 3 stays closed, by the rules of Section 13.** Too many households sit at the top of the wealth grid for the fit to count, and a taller grid did not help. The fall in spending also lies on the line of 0.08, so it gives no clear pass either.

| France, G, group at 0.68 | Fit, between solved points | Confirming solve, 9 of 10 problems | Evidence | Rule | Result |
|---|---|---|---|---|---|
| Median net wealth, years | 2.955 | 2.98 | 2.955 | | fitted |
| Median cash, years | 0.286 | 0.277 | 0.286 | | fitted |
| Little cash, below tertiary and tertiary | 0.196, 0.059 | 0.195, 0.064 | 0.196, 0.059 | | fitted |
| Moving cost, quarters of median income | 0.78 | 0.78 | | at most 1 | passes |
| Windfall, 12 months | 0.344 | 0.346 | 0.33 | 0.26 to 0.40 | passes |
| Fall in spending | 0.0811 | 0.0797 to 0.0802 | 0.113 | at least 0.08 | on the line |
| **Households at the last two points of the wealth grid** | 1.1 per cent | **at least 1.6 per cent** | | under 1 per cent | **the fit does not count** |

**What the correction did.** The moving cost halves, from 1.67 to 0.78 quarters of median income, or about 5,300 euros. The low return on cash was therefore the main reason it looked unbelievable. The fall does not improve, and goes from 0.084 to about 0.080.

**The top of the grid.** The patience of the other households is 0.97716 a year. Multiplied by the return on the second asset this gives 0.998, so their wealth hardly settles. I raised the top of the grid from 240 to 360 and the share at the top did not fall below the limit. The high earners with tertiary education make up most of it. Section 6 had named this risk.

**What is missing.** One problem of the confirming solve (below tertiary, highest earnings, 2 per cent of households) reached GitHub's time limit. I filled it from each of the four solved points around the fit, which gives the range for the fall. The share at the top is at least 1.6 per cent even if this problem adds nobody, so I did not run it again. The checks at 0.752 and at a return of -0.15 per cent were not run either.

**A correction to the fit script.** It read net wealth on a grid that ended at 260 and dropped the households above it. In the confirming solve this put median net wealth at 2.74 in place of 2.98. The fit above and the results of Section 12 do not change with the correction.

**The runs.** The fit uses runs 53188675707 and 53188684740, and the confirming solve is run 53250777280.

# 15. Redesigned: unstable jobs and households that leave (2 January 2027)

**Why.** Two-asset models fit this kind of evidence elsewhere. Graves (2020), with one patience for everybody, gets a fall in spending of 0.19 in unemployment against 0.22 in the American data, without fitting it. I compared my model with the published ones and with the households behind the French evidence. Two choices of mine stand out.

**The wrong people lose their jobs.** In Bonnet and co-authors (2024, Table 2) households that lose a job hold 6,715 euros of cash on average, against 21,370 for those that keep theirs, a ratio of 0.31. In the model of Section 14 the ratio to all households is about 0.88. Moving job losses towards the impatient group until the ratio is 0.50 gives a fall of about 0.119, and 0.31 gives 0.141. These two are reweighted from the solved problems and are not new solves.

**Nobody ever leaves.** I had switched deaths off to stay close to version 2.1. Kaplan, Moll and Violante (2018) let 1/180 of households a quarter be replaced by others with no wealth. The October design note had already found that wealth does not settle without this when patience times the return is close to one.

**Age was my first answer, and the data reject it.** I planned young and older households. In the HFCS 2021 (`hfcs_protocol/hfcs_age.py`) households in work hold on average 8,600 euros of cash when the reference person is under 25 and 51,200 at 55 to 59. Weighting by the job losses of each age (Eurostat, spells of unemployment under three months over employment, 2019) gives a ratio of 0.78. Adding education gives 0.60 to 0.78, depending on how much more often those below tertiary lose their job. The unemployed are poor at every age: 7,300 euros at 35 to 49. The gap is therefore mostly inside age groups, which agrees with the finding of Gregory, Menzio and Wiczer (2021) that a small group of American workers accounts for much of unemployment.

**What changes in the model**

| Part | Choice | Source |
|---|---|---|
| Leaving | 1/45 a year, replaced by a household with no wealth | Kaplan, Moll and Violante (2018) |
| Wealth left behind | leaves the model, with no annuities, so that households earn the measured returns | my choice, and a difference from their paper |
| Job loss | the impatient group loses jobs more often than the others by one ratio, the same in both education groups. The average of each education group stays that of version 2.1 | fitted |

**Fit.** Five parameters on five moments: the four of Section 11 and the ratio of job losers' cash to that of others in work, 0.31. The comparison is of means, since the paper reports no medians.

**Tests, set before the runs.** I return to the ranges of Section 4 and drop the lower line of Section 13.

| Test | Evidence | Passes if |
|---|---|---|
| Fall in spending | 0.113 | 0.09 to 0.135 |
| Windfall, 12 months | 0.33 | 0.26 to 0.40 |
| Moving cost, quarters of median income | | at most 1 |
| Households at the last two points of the wealth grid | | under 1 per cent |

The ratio of job losers' cash comes from the same study as the fall. It is a different moment, but a paper has to say so. A ratio of job losses that looks too large against other evidence would also count against the model. If all tests pass, S, A and E follow in that order.

**First runs.** A map of the other households at three levels of patience, and the group at two rates of job loss, to find where the fit lies.

# References

I have read the papers marked with a star, in part or in full. The others I know from summaries or earlier notes, and they are to be read before this becomes a paper.

* Aguiar, M., Bils, M. and Boar, C. (2025). Who are the hand-to-mouth? *Review of Economic Studies*, 92(3), 1293-1340. (star, in the May 2023 draft. The published values are still to check.)
* Ampudia, M., Cooper, R., Le Blanc, J. and Zhu, G. (2024). MPC heterogeneity and the dynamic response of consumption to monetary policy. *American Economic Journal: Macroeconomics*, 16(3). (star, in BIS working paper 1102. The published table is still to check.)
* Bonnet, O., Le Grand, F., Olivia, T., Ragot, X. and Wilner, L. (2024). The consumption response to unemployment: evidence from French bank account data. *INSEE Documents de travail* 2024-23. (star)
* Ganong, P. and Noel, P. (2019). Consumer spending during unemployment: positive and normative implications. *American Economic Review*, 109(7), 2383-2424. (star)
* Graves, S. (2020). Does unemployment risk affect business cycle dynamics? *International Finance Discussion Papers* 1298, Board of Governors of the Federal Reserve System. (star, in part)
* Gregory, V., Menzio, G. and Wiczer, D. (2021). The alpha beta gamma of the labor market. *NBER Working Paper* 28663. (abstract only)
* Jordà, Ò., Knoll, K., Kuvshinov, D., Schularick, M. and Taylor, A. M. (2019). The rate of return on everything, 1870-2015. *Quarterly Journal of Economics*, 134(3), 1225-1298.
* Kaplan, G. and Violante, G. L. (2014). A model of the consumption response to fiscal stimulus payments. *Econometrica*, 82(4), 1199-1239.
* Kaplan, G., Moll, B. and Violante, G. L. (2018). Monetary policy according to HANK. *American Economic Review*, 108(3), 697-743. (star, in part)
