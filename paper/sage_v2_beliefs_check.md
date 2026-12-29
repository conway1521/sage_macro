---
title: "SAGE, version 2.1: can over-optimism about work explain the fall in spending?"
subtitle: "Robustness check for France. The published calibration is unchanged and no model was run"
author: "Alessandro Conway"
date: "December 2026"
geometry: margin=2.5cm
fontsize: 11pt
linestretch: 1.15
---

**Result.** Probably not. Spending in version 2.1 falls too much after a job loss in France, mainly from fear of long joblessness (`sage_v2_job_loss_check.md`). If the jobless were too optimistic about finding work, that fear would be smaller. French job seekers are indeed too optimistic, but about the next few months and not about the long run. A single factor on their odds of finding work cannot reproduce what they say, so I did not build beliefs into the model.

# 1. The test

**The survey.** I chose the panel of registered job seekers (Crépon and co-authors 2026) before the test. It follows the same people from what they expect to what happens, while the ECB publishes no realised rates of finding work.

**The test.** One factor on the odds of finding work had to match the gaps at 3, 6 and 12 months within two standard errors.

| Within | Expected | Realised | Gap (standard error) | Gap with the best single factor, 1.96 | Miss, in standard errors |
|---|---|---|---|---|---|
| 3 months | 50.7 | 32.6 | 18.1 (0.7) | 13.3 | -7.2 |
| 6 months | 60.9 | 45.9 | 15.1 (0.9) | 17.4 | 2.8 |
| 12 months | 69.3 | 59.5 | 9.8 (1.2) | 18.4 | 7.1 |

The figures are means of eight waves in per cent, read off the authors' chart, and they agree with their published averages within 0.3 points. Two other versions of the test fail as well, with largest misses of 7.5 and 5.2 standard errors (`data/beliefs/stage0_fit.py`).

**Why it fails.** The measured gap shrinks with the horizon, while a single factor makes it grow over the first year. The same factor would have job seekers believe that 88 per cent of them are back in work within two years. They say 74, and the model's true rate is 73, so there is no sign of optimism about long joblessness. The paper does not chart what had happened by two years, so this last comparison is with the model. A belief that fitted the first months only would leave the fear that drives the excess fall almost untouched. That last step is my reading and was not run in the model.

**Losing a job.** Here French workers are too pessimistic. In the ECB survey, French workers expect to lose their job with a chance of about 8.5 per cent in three months, and about 3 per cent are out of work a quarter later (Dias da Silva, Rusinova and Weißler 2023, read by eye off their Figure 4). The second figure includes people who chose to stop working. Such pessimism bears on dread in A and gives workers a reason to save more, but it says nothing about how fast the jobless expect to return.

# 2. The evidence by country

| Belief | France | Germany | Italy |
|---|---|---|---|
| **Finding work**, registered job seekers or household panel | Too optimistic by 24 points at one month and 10 at a year (Crépon and co-authors 2026) | Too optimistic by 5.7 points over two years, 57.0 against 51.3 (Balleer and co-authors 2026b) | none found |
| Finding work within three months, ECB survey, mean | 30 per cent | 24 | 21 |
| **Losing the job**, household panel | see Section 1 | Too pessimistic by 6.2 points over two years, 20.0 against 13.8 (the same) | none found |
| Losing the job within three months, ECB survey, mean and median | 8.5 and 0.9 per cent | 7.8 and 1.1 | 9.6 and 0.9 |

The ECB figures are my averages of its Consumer Expectations Survey from 2020 to 2026 (`data/beliefs/job_beliefs.py`). In version 2.1, 24 per cent of the French unemployed are back in work within three months, and about 1.5 per cent of workers lose their job in a quarter.

# 3. What it means for version 2.1

The assumption that households know the true odds of long joblessness is a fair one for France on this evidence, and the excess fall in spending stays a limit of the model. The other finding points at dread. If workers expect to lose their job more often than they do, dread on the true odds may be too small for people in work. I have not measured by how much, and dread also inherits the excess fall in spending, which works in the other direction.

Beliefs that differ between people might fit better, since the survey finds pessimists beside strong optimists. The answers at two years give little reason to expect a different result.

# References

Dias da Silva, A., Rusinova, D. and Weißler, M. (2023). Consumption effects of job loss expectations: new evidence for the euro area. *ECB Working Paper* 2817.

Balleer, A., Duernecker, G., Forstner, S. and Goensch, J. (2026). The effects of biased labor market expectations on consumption, wealth inequality, and welfare. *American Economic Journal: Macroeconomics*, 18(1), 297-335. I have read the 2022 working version and only the abstract of the published one.

Balleer, A., Duernecker, G., Forstner, S. and Goensch, J. (2026b). Biased expectations and labor market outcomes: evidence from German survey data and implications for the East-West wage gap. *Journal of Monetary Economics*, 159, 103917. Read in the accepted version.

Bonnet, O., Le Grand, F., Olivia, T., Ragot, X. and Wilner, L. (2024). The consumption response to unemployment: evidence from French bank account data. *INSEE Documents de travail* 2024-23.

Crépon, B., Frot, A. and Gaillac, C. (2026). Biases-informed job search guidance: characterization, implications, and targeting support. Working paper with France Travail, arXiv 2608.16827.

European Central Bank. Consumer Expectations Survey, series Q2300 and Q2350.
