---
title: "SAGE, version 3: scoping note"
subtitle: "Housing over the life cycle, French pilot with G alone. Nothing here is built"
author: "Alessandro Conway"
date: "December 2026"
geometry: margin=2.5cm
fontsize: 11pt
linestretch: 1.15
---

**Version 3 is closed. Gate 0, on 28 December 2026, said stop, and I decided to stop.** Homeowners with little cash are 0.0285 of French households not retired, with a standard error of 0.0032. The rule in Section 7 stops version 3 below 0.03. The estimate is close to the line, but their differences by education and by age are also too small for the survey to measure well, so the pilot's main test would have said little in France. Section 9 gives the figures. The rest of the note is the design as it stood before the result.

**Recommendation before Gate 0.** Go on to the pilot, but only after one HFCS table shows that there are enough homeowners with little cash to explain. On version 2's definition of cash, homeowners are 31 per cent of the French hand-to-mouth who are not retired. The other 69 per cent are tenants, and housing cannot account for them.

# 1. The question, restated

Does housing over the life cycle produce homeowners with little cash, by age and education, as in the HFCS, and does it bring the fall in spending on job loss closer to the French evidence?

The earlier wording spoke of the wealthy hand-to-mouth, who are 0.225 of French households not retired. That group is wider than homeowners. The narrow definition of cash counts saving accounts, the Livret A among them, as illiquid wealth, so a tenant with a Livret A and a low current account is "wealthy". The table separates the two, using hand-to-mouth rates by tenure from `data/hfcs_targets.csv`. The rows marked "derived" are my calculation from those rates.

| HFCS 2021, not retired, narrow cash | France | Germany | Italy |
|---|---|---|---|
| Hand-to-mouth | 0.268 | 0.252 | 0.203 |
| among owners of their home | 0.167 | 0.152 | 0.138 |
| among tenants | 0.370 | 0.321 | 0.345 |
| Ownership rate (derived) | 0.50 | 0.41 | 0.69 |
| Homeowners with little cash, share of all (derived) | 0.084 | 0.062 | 0.095 |
| Homeowners as a share of the hand-to-mouth (derived) | 0.31 | 0.25 | 0.47 |
| Tenants among the wealthy hand-to-mouth, at least (derived) | 0.63 | 0.63 | 0.18 |

I therefore count saving accounts as cash in version 3, and I define the group of interest as homeowners whose cash is at most one week of income. On this definition the French hand-to-mouth are 0.139 of households not retired, 0.196 below tertiary and 0.059 with tertiary education. The share who own is not yet known. It should be at most about 0.084, because adding saving accounts can only raise cash, apart from a small adjustment for banknotes.

**The numbers to beat change with the definition.** Version 2.1 was refitted this way on 27 December, and the run logs give the French results below.

| Version 2.1, France, G | narrow cash | saving accounts as cash | evidence |
|---|---|---|---|
| Spent from a windfall in 12 months | 0.73 | 0.47 | 0.33 |
| Fall in spending, first 20 weeks | 0.165 | 0.162 | 0.044 (Sweden) |
| Fall in spending, six months | 0.171 | 0.167 | 0.113 |
| Patience a year, tertiary and below | 0.82 and 0.69 | 0.96 and 0.86 | |

The wider definition repairs most of the windfall miss without any housing. It leaves the fall on job loss almost where it was, so that fall is what version 3 has left to explain. More cash and more patience hardly moved it, which is a warning that housing may not move it either.

# 2. What to take from Kaplan, Mitman and Violante (2020)

I read the published article. Its appendices, which hold the recursive problem and the numerical details, are still to be read before any code is written.

| Part of their model | Pilot | Reason |
|---|---|---|
| Life cycle, work then retirement | keep | the tests are by age |
| Housing services in utility | keep | a house is worth having for its use, with falling marginal value |
| Discrete house sizes, a minimum size to own | keep | ownership takes time to reach |
| Extra utility from owning | keep, fitted | sets the ownership rate |
| Cost of selling | keep, French costs | makes housing wealth hard to spend |
| Long mortgages with compulsory repayment | keep, French terms | payments go on after a job loss |
| Limits on the loan and on payments at purchase | keep, French limits | same |
| Bequest motive | keep | the old hold on to their homes |
| Two-year period, no unemployment | replace | a quarter and version 2's job risk are needed for six months out of work |
| Cash-out refinancing and home equity credit lines | drop | home equity withdrawal is not possible in France (ESRB 2019) |
| Default and mortgage pricing | drop | a sale always repays the loan in this design (Section 3) |
| Moving house prices, credit and belief shocks, construction | drop | house prices are held fixed |
| Tax deduction of mortgage interest, US tax schedule | drop | incomes here are after tax |

Two findings from the reading matter. First, their houses carry no price risk of their own, since prices move only in the aggregate. Their borrowers are held back by utility, amortisation and limits at purchase. Second, they say the model generates wealthy hand-to-mouth households but report neither their share nor their split by education. Their evidence is an aggregate propensity to consume of 0.395 over two years. The paper is therefore a sound source for the design and no proof that it will pass my tests.

# 3. The design

**Ages.** Households enter at 25, retire at 63 and live to at most 99, with the chance of dying at each age from the official life table. The period is a quarter. Work covers 152 quarters and retirement up to 148.

**Income and job risk.** The two education groups, the five permanent types, the income process, the unemployment durations, the benefits by quarter and the means-tested floor are version 2's. Two things are new. Income follows an age profile by education, and pensions replace a fixed share of late-career income. The persistent part starts from its long-run distribution, so income dispersion does not widen with age. This simplification is checked against income by age in the HFCS.

**Preferences.** Utility follows Kaplan, Mitman and Violante, with consumption and housing services combined at a constant elasticity and adjusted for household size by age. There is one level of patience for everybody. Version 2 needed a patience gap to match education, and the third two-asset design showed that such a gap puts the wealthy hand-to-mouth in the wrong group. Differences by education must now come from income, job risk and housing.

**Tenants.** Rent is a fixed share of persistent income, as I decided on 26 October, so it does not fall when a job is lost. Tenants beyond insured unemployment receive the TaxBEN housing benefit.

**Owners.** There are four house sizes at a fixed price. A buyer pays the French purchase costs in cash, borrows within two limits, and pays running costs every quarter. A seller pays the selling cost and repays the loan.

**Mortgages.** The payment is constant and set at purchase. The loan has five possible sizes relative to the price and five stages of repayment, passed at random with the right average length. This keeps payments exact and approximates only the date of the last one, and it is checked once against a loan followed quarter by quarter. Owners cannot borrow again against the house.

**No default.** The largest loan is 0.965 of the price, which is one less the selling cost of 3.5 per cent. A sale then always repays the loan. The limit is a modelling restriction, close to the 0.95 in Kaplan, Mitman and Violante, and France has no legal one. In 2019, 15 per cent of new French loans exceeded the full price, and the model cannot produce these.

**The floor pays no mortgages.** It tops up income before the mortgage payment. In the second design the floor in effect repaid loans, and this rule prevents it.

**House-price risk.** It is left out of the base pilot. In my reading of the record, the second design failed because a house was a financial asset paying about 4 per cent, funded at about 1 per cent by a loan that never had to be repaid. Housing in utility, compulsory repayment and the payment limit remove most of that. If owners still crowd at the loan limit, the single fallback is a shock to the price received at sale. Giacoletti (2021) studies this risk in California and an earlier version finds that it does not grow with the time a house is held. A shock at sale needs no extra state. I found no French estimate, so the figure would be flagged as transferred between countries, and the rule for a sale that does not cover the loan would have to be settled first.

# 4. Parameters, targets and tests

## 4.1 Set from a source

"To read" means that the source is named but the number has not been taken from it yet.

| Parameter | Value | Source | Status |
|---|---|---|---|
| Income process, durations, benefits, floor | version 2 | version 2 note, Sections 2 and 4 | in hand |
| Risk aversion | 2 | version 2, and Kaplan, Mitman and Violante (2020) | in hand |
| Elasticity between housing and consumption | 1.25 | the same, after Piazzesi, Schneider and Tuzel (2007) | in hand, US |
| Retirement age | 63 | average age of 62 years 11 months in 2024, DREES (2026) | in hand |
| Pension over late-career earnings | 0.59 | Eurostat `ilc_pnp3`, France 2021 | in hand |
| Survival by age | table | INSEE life tables, or Eurostat `demo_mlifetable` | to read |
| Income by age and education | profile | HFCS 2021, disposable income | HFCS table |
| Household size by age | profile | HFCS 2021, modified OECD scale | HFCS table |
| Wealth and tenure at entry | distribution | HFCS 2021, ages 25 to 29 | HFCS table |
| Real return on cash | between -1.4 and 0.1 per cent a year | ECB rates on overnight deposits (0.09) and deposits at notice (1.66), less inflation of 1.51, 2003 to 2021 | weights from an HFCS table |
| Real mortgage rate | 1.56 per cent a year | ECB rate on new housing loans (3.07) less the same inflation | in hand |
| Length of the loan | 22.4 years | ACPR (2026), mean for 2025 | in hand |
| Payment limit | 0.35 of income | HCSF rule, reported in ACPR (2026) | in hand |
| Largest loan | 0.965 of the price | one less the selling cost | restriction |
| Purchase and selling costs | 10.65 and 3.49 per cent | Andrews, Caldera Sánchez and Johansson (2011) | in hand, 2009, read off a chart |
| Rent of tenants | 0.225 of income | Eurostat `ilc_mded02`, 2025 | in hand |
| Net rent over price | 4.05 per cent a year | Jordà and co-authors (2019) database, 1980 to 2015 | in hand |
| Running costs of a home | none yet | French housing satellite account (SDES) | to read |
| House price growth | zero | prices held fixed | restriction |

The payment limit is applied to the nominal payment, as banks do, which caps the loan at about 5.7 years of income. Payments in the model are constant in real terms, at 5.3 per cent of the loan a year. A French borrower's payment starts nearer 6.2 per cent and is then eroded by inflation, so the model understates the burden early in the loan.

## 4.2 Fitted, one moment each

| Parameter | Moment, France, HFCS 2021 | Value |
|---|---|---|
| Patience | median of cash plus home equity over income, not retired | HFCS table |
| Taste for housing | median home value over income, owners not retired | HFCS table |
| Extra utility from owning | ownership rate, not retired | 0.50, derived |
| Smallest house to buy | ownership rate, under 35 | HFCS table |
| Strength of the bequest motive | median wealth around 75 over median wealth around 50 | HFCS table |
| Bequests as a luxury | lower quartile of wealth at 70 to 79 over median income | HFCS table |

Six parameters face six moments. Cash plus home equity is used in place of net worth because the model has no businesses, second homes or life insurance.

**A risk visible before any run.** At these inputs owning is much cheaper than renting. Interest and transaction costs spread over 20 years come to about 2.3 per cent of the price a year, against a net rent of 4.05. Running costs fall on both sides. Many more households than in the data may want to own, held back only by the cash and payment limits. The extra utility from owning could then have to fall below one, which would mean that owning is disliked. I would report that as a weakness of the design. Part of the reason may be that 17 per cent of French households rent social housing (INSEE, Enquête Logement 2020), which the pilot does not model.

## 4.3 Tests, never used in the fit

| Test | Evidence |
|---|---|
| **Homeowners with little cash: total, by education, by age** | HFCS table |
| **Fall in spending over six months out of work** | 0.113, Bonnet and co-authors (2024) |
| Spent from a windfall in 12 months | 0.33, HFCS 2021 |
| Hand-to-mouth, all households not retired | 0.139, and 0.196 and 0.059 by education |
| Ownership by age | 45 per cent at 30 to 39, 57 at 40 to 49, 64 at 50 to 59, 69 at 60 to 69 (INSEE, Enquête Logement 2020) |
| Owners with a loan, by age | 40, 43, 25 and 8 per cent at the same ages |
| Outstanding loan over home value | median 0.44, 90th percentile 0.90, HFCS 2021 |
| Loan over price at purchase | mean 0.89 in 2019 and 0.80 in 2025, ACPR |
| Payment over income at purchase | mean 0.30 in 2025, ACPR |
| Owners who move in a year | about 5 per cent, SDES |

**Measuring the fall as the study does.** Bonnet and co-authors count mortgage repayments as saving, not spending. They also leave out rent paid by bank transfer, while rent paid by direct debit or cheque is included. The pilot's main measure therefore excludes both mortgage payments and rent. This matters for the test, because rent in the model does not fall on job loss. If rent were a fifth of spending, a fall of 0.17 in everything else would read as 0.14 in total, and the pilot would seem to pass on a definition alone. The fall including rent is reported beside it. Their liquid assets include the Livret A, which agrees with the definition of cash used here.

# 5. The missing HFCS tables

These are the first data job. They run on the M4, only aggregates come back, cells under 30 households are suppressed, and rows are appended to `data/hfcs_targets.csv`. The 2021 wave is used for France, Germany and Italy, so the job is done once.

1. **Cash at most one week of income, saving accounts counted**, by tenure (owner with a loan, owner without, tenant), education and age (25 to 34, 35 to 44, 45 to 54, 55 to 64), not retired. The same on the narrow definition, for comparison.
2. **Ownership, and owners with a loan**, by the same ages and education, and for 65 to 74 and 75 and over.
3. **Poor and wealthy hand-to-mouth** by age and education, on both definitions, as the handover asks.
4. **Cash plus home equity** over disposable income: quartiles by age and education.
5. **Home value over income** and **loan over home value** among owners: quartiles by age.
6. **Disposable income and household size** by age and education, including the retired.
7. **Cash, home equity and tenure** at 25 to 29, by education.
8. **Split of cash** into current accounts, saving accounts and securities, for the return on cash.

Table 1 crosses 24 cells. France has 6,915 households not retired and should fill them. Germany has 2,492, so ages are also reported as under 45 and 45 and over.

# 6. Solve time and memory

These are estimates from arithmetic and recorded timings. Nothing has been run.

**Size.** Version 2's 231 income states fall to 77 once the purely transitory part is folded into cash on hand. A household is a tenant, or owns one of four houses with one of 25 loan positions or none, which gives 105 housing states. With 100 cash points there are about 0.8 million points at each working age.

| | estimate | limit |
|---|---|---|
| Memory for one stored choice, all ages | 1.1 GB | |
| Memory for one household type, four stored choices | 4 to 5 GB | 16 GB |
| The same without folding the transitory part | about 13 GB | 16 GB, too tight |
| Time for one household type | 10 to 30 minutes | 6 hours a job |
| One round of the fit, seven points by ten types, 20 jobs at a time | 1 to 2 hours | |
| Full calibration, up to 12 rounds | 12 to 25 hours | |

The recorded speed of the two-asset solver, about 0.7 microseconds a point on four threads, would give 2 to 5 minutes for the backward pass. I allow 10 to 30 because the choice of house and loan is new, and the windfall and job-loss measures need passes of their own. The runner's limits are GitHub's published ones for public repositories: four processors, 16 GB, six hours and 20 jobs at once on the free plan.

**Why this should be easier than before.** The earlier designs iterated to a fixed point, and most of their 1,000 to 5,000 steps went on households switching back and forth between keeping and adjusting. With a last age, the problem is solved once backwards and never iterated. Jumps in choices remain and still need care, so the accuracy check on a finer grid stays.

**Exactness.** With housing off, a flat age profile and no retirement or ageing, the model must return version 2.1's G. This is the first test of any code.

# 7. The stop rule

The thresholds below are fixed now. They are judgements about what would make version 3 worth its cost, not statistical tests.

**Gate 0, before any code.** Two inputs are needed: table 1 of Section 5, and one run of version 2.1 with saving accounts as cash for its six-month fall. Stop if homeowners with little cash are under 0.03 of French households not retired. They would then be about a fifth of the hand-to-mouth, too few to matter.

**Gate 1, the solver.** The exactness test passes. One household type solves within 60 minutes and 12 GB, and a finer grid moves no target or test by more than 2 per cent. If not, one redesign of the grid is allowed.

**Gate 2, the fit.** Within 12 rounds, both ownership rates are within 0.03 of the data and the other four moments within 10 per cent. The extra utility from owning is at least 0.9.

**Gate 3, the tests.** All must hold.

| Test | Pass |
|---|---|
| Homeowners with little cash, total | within one third of the HFCS share |
| by education | more common below tertiary, with at least half of the HFCS gap |
| by age | the same ordering of under 45 and 45 and over, with at least half of the HFCS gap |
| Fall in spending, six months, without rent and mortgage payments | at most 0.142 |
| Spent from a windfall in 12 months | between 0.19 and 0.47 |

The limit of 0.142 is half the distance from version 2.1 (0.171) to the evidence (0.113). If the run in Gate 0 gives another starting point, the limit becomes the new midpoint. The windfall range allows a miss no larger than version 2.1's on the same definition, in either direction, because the third design failed by going too low. If the HFCS gap by age is smaller than twice its standard error, the age test is reported and not used.

**One fallback.** If Gate 2 or 3 fails and more than half of the owners with a loan are at the loan limit, price risk at sale is added and the pilot is fitted once more. Any other failure, or a second one, ends version 3. Version 2.1 then stands, and the result is written up in a page.

# 8. What I expect, and what stays open

In my view the homeowners' test has a fair chance, because fees, compulsory repayment and no borrowing against the house all keep young owners short of cash. The fall on job loss is the more doubtful one. Owners who must keep paying a mortgage may cut other spending by more, and better buffers hardly moved the fall in version 2.1. The two tests could therefore pull against each other, which is why both are required.

Four limits are accepted for the pilot. Social housing is not modelled, inheritances after 25 are left out, house prices do not grow, and price risk is absent unless the fallback is used.

Before any code is written I still have to:

- read the appendices of Kaplan, Mitman and Violante (2020)
- read the French running costs of housing
- read the published figure in Giacoletti (2021), only if the fallback is needed
- decide whether the pilot goes on once Gate 0 is known

# 9. Gate 0: the result

The HFCS tables of Section 5 were computed on 28 December 2026 with `hfcs_protocol/hfcs_housing.py`. Where they repeat an earlier definition they match the existing figures to five decimals. The unit is households not retired in 2021, with standard errors in brackets.

| Share of households | France | Germany | Italy |
|---|---|---|---|
| Little cash, saving accounts counted | 0.139 (0.008) | 0.168 (0.012) | 0.172 (0.038) |
| **of these, homeowners** | **0.029 (0.003)** | **0.025 (0.004)** | **0.078 (0.010)** |
| homeowners with a loan | 0.019 (0.002) | 0.012 (0.003) | 0.017 (0.005) |
| homeowners without a loan | 0.009 (0.002) | 0.013 (0.003) | 0.061 (0.008) |
| tenants | 0.110 (0.008) | 0.143 (0.011) | 0.094 (0.040) |
| Homeowners as a share of those with little cash | 0.21 (0.02) | 0.15 (0.02) | 0.45 (0.08) |

| Homeowners with little cash, difference | France | Germany | Italy |
|---|---|---|---|
| below tertiary less tertiary | 0.010 (0.006) | 0.010 (0.009) | 0.019 (0.026) |
| under 45 less 45 and over | -0.009 (0.007) | -0.021 (0.009) | -0.026 (0.020) |
| the first row, narrow cash | 0.004 (0.010) | 0.030 (0.013) | 0.041 (0.027) |

**Reading.** Three things follow. In France about four in five households with little cash are tenants, whom housing wealth cannot explain. The French gap by education is also among tenants, at 0.127 (0.012), while homeowners as a whole show no clear gap on either definition of cash. The earlier view that homeowners with little cash are concentrated below tertiary education came from tenants with saving accounts. Finally, neither French difference reaches twice its standard error, so the tests by education and by age could hardly tell a good model from a poor one. Homeowners with a loan do show a gap by education of 0.010 (0.005), just over two standard errors, but this group is only 0.019 of households.

**How close the call is.** The French share is half a standard error below 0.03, so the survey cannot say that the true share is below the line. The rule was set on the estimate before the table was seen, and I keep to it. The weak gaps by education and age point the same way and do not depend on where the line is.

**The starting point for the fall.** The second input of Gate 0 came in after the decision. With saving accounts as cash, version 2.1's fall over six months is 0.167 in France, against 0.171 on the narrow definition. The limit in Gate 3 would have become 0.140. It does not bear on the result.

**Germany and Italy.** Germany is below the line as well. Italy is well above it, but most of its homeowners with little cash have no mortgage, and I know of no Italian evidence on spending after a job loss that matches the French study. Moving the pilot to Italy would be a different project with a different question.

# References

ACPR (2020). Le financement de l'habitat en 2019. *Analyses et synthèses* 114.

ACPR (2026). Le financement de l'habitat en 2025. *Analyses et synthèses* 183.

Andrews, D., Caldera Sánchez, A. and Johansson, Å. (2011). Housing markets and structural policies in OECD countries. *OECD Economics Department Working Papers* 836.

Bonnet, O., Le Grand, F., Olivia, T., Ragot, X. and Wilner, L. (2024). The consumption response to unemployment: evidence from French bank account data. *INSEE Documents de travail* 2024-23.

DREES (2026). *Les retraités et les retraites*, 2026 edition.

ESRB (2019). *Vulnerabilities in the residential real estate sectors of the EEA countries*.

Giacoletti, M. (2021). Idiosyncratic risk in housing markets. *Review of Financial Studies* 34(8). Only the 2017 working version was read.

INSEE (2023). Ownership by age of the reference person, from the Enquête Logement 2020 (CGDD-SDES), metropolitan France. https://www.insee.fr/fr/statistiques/7666867

Jordà, Ò., Knoll, K., Kuvshinov, D., Schularick, M. and Taylor, A. M. (2019). The rate of return on everything, 1870-2015. *Quarterly Journal of Economics* 134(3), 1225-1298.

Kaplan, G., Mitman, K. and Violante, G. L. (2020). The housing boom and bust: model meets evidence. *Journal of Political Economy* 128(9), 3285-3345.

Piazzesi, M., Schneider, M. and Tuzel, S. (2007). Housing, consumption and asset pricing. *Journal of Financial Economics* 83(3), 531-569.

SDES. *Chiffres clés du logement*. Mobility of owner-occupiers.

This paper uses data from the Eurosystem Household Finance and Consumption Survey.
