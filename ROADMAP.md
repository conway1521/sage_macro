# Version 3: what people believe about their jobs

**Stopped at stage 0 on 29 December 2026.** The evidence check failed its line, so no model was run and version 2.1 stands. Job seekers in France are too optimistic about the next few months and not about the long run, which is where the model's excess fear lies. The result comes first, and the plan follows as it stood before the check.

Version 2.1 is the current model and does not wait for this page. Version 3 would have let households act on what they believe about losing and finding work, where version 2.1 assumes that they know the true odds.

## Stage 0: the result

**The survey.** I chose the panel of registered job seekers (Crépon and co-authors 2026) before the test. It follows the same people from what they expect to what happens, while the ECB publishes no realised rates of finding work.

**The test.** One factor on the odds of finding work had to match the gaps at 3, 6 and 12 months within two standard errors.

| Within | Expected | Realised | Gap (standard error) | Gap with the best single factor, 1.96 | Miss, in standard errors |
|---|---|---|---|---|---|
| 3 months | 50.7 | 32.6 | 18.1 (0.7) | 13.3 | -7.2 |
| 6 months | 60.9 | 45.9 | 15.1 (0.9) | 17.4 | 2.8 |
| 12 months | 69.3 | 59.5 | 9.8 (1.2) | 18.4 | 7.1 |

The figures are means of eight waves in per cent, read off the authors' chart, and they agree with their published averages within 0.3 points. Two other versions of the test fail as well, with largest misses of 7.5 and 5.2 standard errors (`data/beliefs/stage0_fit.py`).

**Why it fails.** The measured gap shrinks with the horizon, while a single factor makes it grow over the first year. The same factor would have job seekers believe that 88 per cent of them are back in work within two years. They say 74, and the model's true rate is 73, so there is no sign of optimism about long joblessness. The paper does not chart what had happened by two years, so this last comparison is with the model. A belief that fitted the first months only would leave the fear that drives the excess fall almost untouched. That last step is my reading and was not run in the model.

**Losing a job.** The gap exists for France after all. In the ECB survey, French workers expect to lose their job with a chance of about 8.5 per cent in three months, and about 3 per cent are out of work a quarter later (Dias da Silva, Rusinova and Weißler 2023, read by eye off their Figure 4). The second figure includes people who chose to stop working. Such pessimism bears on dread in A and gives workers a reason to save more, but it says nothing about how fast the jobless expect to return.

I did not ask the authors for the gaps by education, since the test had already failed.

**What would reopen it.** Beliefs that differ between people might fit, since the survey finds pessimists beside strong optimists. That would be a new design with its own rule, and the answers at two years give little reason to expect a different result.

## The question

Do people fear job loss too much and long joblessness too little, and what does that do to their saving, their spending and their wellbeing?

Three things make this the right next step in my view. It is the only candidate that bears on both the largest economic miss and a dimension of wellbeing, since dread of job loss in A is a belief about the future. Survey evidence exists for each of the three countries, although it is uneven. It also needs no new asset and no new household state, so the solver keeps its size and version 2.1 is returned exactly when beliefs equal the true odds.

## Why now

Spending in France falls by 16.7 per cent over six months out of work in version 2.1, against 11.3 in French bank accounts. A [robustness check](paper/sage_v2_job_loss_check.md) traced the excess to fear of long joblessness. Better labour market data bring the fall to between 14.6 and 16.6 per cent, so data alone do not close the gap. Bonnet and co-authors (2024) themselves name over-optimism about finding work as a possible reason for the pattern they find.

Balleer, Duernecker, Forstner and Goensch (2026) have put biased beliefs about work into a life-cycle model of saving for the United States. Version 3 would bring the idea to Europe, test it on spending after a job loss, and add what it means for wellbeing.

## What the evidence says

| Belief | France | Germany | Italy |
|---|---|---|---|
| **Finding work**, registered job seekers or household panel | Too optimistic by 24 points at one month and 10 at a year (Crépon and co-authors 2026) | Too optimistic by 5.7 points over two years, 57.0 against 51.3 (Balleer and co-authors 2026b) | none found |
| Finding work within three months, ECB survey, mean | 30 per cent | 24 | 21 |
| **Losing the job**, household panel | see stage 0 | Too pessimistic by 6.2 points over two years, 20.0 against 13.8 (the same) | none found |
| Losing the job within three months, ECB survey, mean and median | 8.5 and 0.9 per cent | 7.8 and 1.1 | 9.6 and 0.9 |

The ECB figures are my averages of its Consumer Expectations Survey from 2020 to 2026 (`data/beliefs/job_beliefs.py`). In version 2.1, 24 per cent of the French unemployed are back in work within three months, and about 1.5 per cent of workers lose their job in a quarter.

**Four weaknesses are visible already.**

1. **The French surveys disagree.** Registered job seekers put their chance of work within three months at 50 per cent, and the ECB's respondents at 30. The questions and the samples differ, and the ECB has only about 150 unemployed French respondents a wave. The first survey had a response rate of about 15 per cent, corrected by weights, and is a working paper.
2. **The optimism is mostly about the near future.** Registered job seekers put their chance of work within two years at 74 per cent, close to the 70 in version 2.1, while the excess fall comes from fear of the long run. The effect could be small.
3. **Education may point the wrong way.** The model's excess is among households without a degree. In the United States they are also the most optimistic, but in the French survey the most optimistic group has more graduates than the most pessimistic one (46 per cent against 35).
4. **The average fear of losing a job comes from a minority.** The median answer is about 1 per cent, so one common belief for everybody would misstate it.

## What would change in the model

| Part | Version 2.1 | Version 3 |
|---|---|---|
| Choices | made on the true odds of losing and finding work | made on believed odds |
| What happens to households | the true odds | the same |
| Dread of job loss, in A | the true odds | believed odds |
| Wellbeing | one account | what people live through, with the cost of mistaken beliefs shown separately |

Beliefs about finding work need one number a country, a common factor on the odds of leaving unemployment for work. Beliefs about losing work need a second. Each is fitted to the measured gap between what people expect and what then happens to them, never to spending. Patience is refitted as before.

## Stages and stop rules

The lines are set now, before any run. France with G alone comes first. It starts from version 2.1 with the inactivity rate for ages 25 to 54, where the fall is 15.5 per cent.

| Stage | Work | Go on only if |
|---|---|---|
| **0. Evidence** | Extract the French gaps at 3, 6 and 12 months with their errors, ask the authors for them by education, and settle which survey is the main one. Find the French gap for losing a job. | One factor fits the gaps at 3, 6 and 12 months within two standard errors, and the main survey is chosen before any model run |
| **1. Quick test** | Two full runs on GitHub with patience held fixed, one for each French survey, on beliefs about finding work only | The fall is at most 13.4 per cent with the main survey |
| **2. French pilot** | Add beliefs about losing work and refit patience | All the tests below hold |
| **3. Dimensions** | Switch on A, then S and E, for France, with dread on believed odds | Each dimension switched off returns the pilot exactly, and correct beliefs return version 2.1 |
| **4. Germany and Italy** | Germany on its own panel, Italy on the ECB survey only, flagged as weaker | The same rules, with Italy reported as a sensitivity if its belief cannot be measured |
| **5. Results** | The job insecurity and benefit scenarios of version 2.1, run again | Version 2.1's main results are confirmed, or the changes are reported |

The line of 13.4 is the midpoint between the starting fall of 15.5 and the 11.3 in the data, the same rule as for housing. It is stricter than the 14.0 used in the robustness check because the starting point is lower.

**Tests for the French pilot, none of them used in the fit**

| Test | Pass |
|---|---|
| Fall in spending, six months | at most 13.4 per cent |
| Its timing | the cut per euro lost is larger in the second quarter than in the first, as in the bank accounts |
| Its pattern by cash | households with the least cash cut most per euro lost, and those with the most cut least |
| Spent from a windfall in 12 months | between 0.19 and 0.47 |
| Registered job seekers' belief at 24 months | within 5 points of the survey's 74 per cent |

If stage 0 or 1 fails, version 3 stops there, at the cost of some reading and two runs. If the pilot fails, one page records why and version 2.1 stands. No line moves after a run has been seen.

**What I expect.** Stage 1 could go either way. Removing the flow into inactivity altogether brings the fall to 10.2 per cent, so changing the odds households face can be enough. Measured beliefs move the near future most, however, and they are a much smaller change than that test.

## Candidates I set aside

| Candidate | Why not now |
|---|---|
| Housing over the life cycle | Closed on 28 December 2026. Homeowners with little cash are 0.0285 of French households not retired, under the line of 0.03, and four in five households with little cash are tenants. The [scoping note](paper/sage_v3_scope.md) has the design and the result. |
| A generic illiquid asset, or housing without a life cycle | Three designs were tried on the quarterly model and failed (`docs/history/V3_START.md`, sections 139 to 141). |
| Wealth at the top | The richest tenth hold 36 to 42 per cent of liquid wealth in the model and 69 to 81 in the HFCS. It is a real miss, but it bears little on job loss or on the dimensions. |
| Hiring and wages that respond to policy | Worth doing after beliefs, since how benefits affect job finding depends on what job seekers expect. |
| An interest rate set within the model, more countries, moves between places | Left out for the reasons in the [model note](paper/sage_v2_note.pdf). |

These figures use data from the Eurosystem Household Finance and Consumption Survey and the ECB Consumer Expectations Survey.

## References

Dias da Silva, A., Rusinova, D. and Weißler, M. (2023). Consumption effects of job loss expectations: new evidence for the euro area. *ECB Working Paper* 2817.

Balleer, A., Duernecker, G., Forstner, S. and Goensch, J. (2026). The effects of biased labor market expectations on consumption, wealth inequality, and welfare. *American Economic Journal: Macroeconomics*, 18(1), 297-335. I have read the 2022 working version and only the abstract of the published one.

Balleer, A., Duernecker, G., Forstner, S. and Goensch, J. (2026b). Biased expectations and labor market outcomes: evidence from German survey data and implications for the East-West wage gap. *Journal of Monetary Economics*, 159, 103917. Read in the accepted version.

Bonnet, O., Le Grand, F., Olivia, T., Ragot, X. and Wilner, L. (2024). The consumption response to unemployment: evidence from French bank account data. *INSEE Documents de travail* 2024-23.

Crépon, B., Frot, A. and Gaillac, C. (2026). Biases-informed job search guidance: characterization, implications, and targeting support. Working paper with France Travail, arXiv 2608.16827.

European Central Bank. Consumer Expectations Survey, series Q2300 and Q2350.
