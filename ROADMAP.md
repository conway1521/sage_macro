# Version 3: two assets

**Version 3 is being redesigned (2 January 2027), and version 2.1 stands until it passes.** Job losers in the model are too rich and nobody ever leaves it, and both are being corrected (Section 15 of [the two-asset note](paper/sage_v3_two_assets.md)). S, A and E follow if the tests pass.

The last result before this was a miss. With two assets and a group of impatient households, the model matches French wealth, cash, little cash and windfall spending. With the return on cash corrected, the cost of moving money falls to about 5,300 euros, which is believable. The fall in spending after a job loss stays too small, at about 0.080 against 0.113. The fit also does not count under the rules set beforehand, because at least 1.6 per cent of households sit at the top of the wealth grid. Details are in Sections 12 to 14 of [the two-asset note](paper/sage_v3_two_assets.md). 

The text below is the plan as it stood before the result.

Version 2.1 is the current model and does not wait for this page. I decided on 30 December 2026 that version 3 will have two assets, cash and wealth that is costly to reach. Its design is drafted in [the two-asset note](paper/sage_v3_two_assets.md). A test for France comes first, to say how much of the spending miss a restated wealth side can close and what else the design needs. Firms that respond, the earlier plan, move to a later version and are kept below.

## Why two assets

The median French household not yet retired has net wealth of about three years of income (HFCS 2021). In version 2.1 the median is under two months, because the model holds only cash. To keep households that poor, patience has to be very low, and one level per education group has to describe both people who never save and people with years of wealth. The spending, windfall and savings misses may all come from this.

## What earlier attempts say

| Version | Fall after a job loss | Spent from a windfall in 12 months |
|---|---|---|
| Annual, one asset, three countries | 0.15 to 0.25 | 0.31 to 0.41 |
| Annual, two assets, fitted to net wealth | 0.07 to 0.11 | 0.11 to 0.17 |
| Quarterly, two assets, Germany, fit not settled | 0.18 to 0.20 | 0.42 to 0.47 |

The measures differ between the annual and quarterly rows. With realistic wealth the fall is small but too little of a windfall is spent. Without it a second asset changes little. The design therefore has to hold net wealth, cash and the spread of both at once.

## The test

France, G, one asset fitted to all net wealth as if every euro could be spent at once (`SAGE_Bewley/scripts/v3_net_wealth.jl`, which holds the reading rules, set before any run). Locking wealth away should only weaken it as a buffer, so the fall found there is read as the smallest a two-asset model at the same wealth would give. Job losers in the French study hold about 3.3 months of income in cash and almost no other financial wealth, so the cut is also reported for losers with 2 to 4.5 months.

**Result (30 December 2026): wealth is enough to close the gap in the fall.** With patience of 0.9706 the middle household has 2.87 years of income in wealth, within the 5 per cent I allowed around 2.955, and almost nobody sits at the top of the grid (run 52689731323).

| France, G | Version 2.1, saving accounts as cash | One asset fitted to all wealth | Evidence |
|---|---|---|---|
| Fall in spending, mean of the first two quarters out of work | 0.167 | 0.048 | 0.113 |
| Cut per euro lost, job losers with 2 to 4.5 months of income in cash | 0.78 | 0.33 | 0.34 to 0.36, all job losers |
| Spent from a windfall in 12 months | 0.47 | 0.08 | 0.33 |

The evidence on the fall lies between the two columns, so by the rules set beforehand the two-asset model is built with nothing added. Windfall spending also lies between them, and it is now far too low, which makes it the harder test. Two cautions apply. Job losers in this version hold 51 months of income on average, far more than in the French study. The fall is the smallest a two-asset model should give, which I expect and have not proved.

# Later: firms that respond

Set aside on 30 December 2026 in favour of two assets. Nothing here is built. It would let hiring, and with it the chance of finding work, respond to policy, where version 2.1 holds both fixed.

## The question

When benefits or job security change, firms change how much they hire. Does that overturn what version 2.1 says about wellbeing?

## Why this one

**Version 2.1 cannot answer it, and the evidence disagrees on the sign.** When benefits rise, people search less. What firms do next decides the final effect.

| Evidence | What firms' response does | Effect on unemployment, against the household response alone |
|---|---|---|
| Austria, longer benefits for older workers (Lalive, Landais and Zweimüller 2015) | Other job seekers find work faster, since fewer compete for the same jobs | about a quarter smaller |
| Germany, the Hartz IV cut (Hochmuth and co-authors 2021) | Firms post more vacancies when benefits fall | about twice as large |

Landais, Michaillat and Saez (2018) show why both can happen. If jobs are scarce, less search by some leaves more jobs for others. If higher benefits push up wages, firms hire less.

**It could change my published results.** In version 2.1 a 10 per cent rise in benefits gains 0.004, 0.004 and 0.001 points of life satisfaction a head in France, Germany and Italy with dread at full size. Those totals leave out the cost of longer spells to the budget, and any response by firms. A rough calculation of mine, scaling the published terms, gives this (`data/labour/firm_response_rough.py`).

| Total effect, points a head | France | Germany | Italy |
|---|---|---|---|
| As published | 0.004 | 0.004 | 0.001 |
| Longer spells charged to the budget, firms do not respond | 0.002 | 0.003 | 0.000 |
| and firms respond as in Austria | 0.003 | 0.004 | 0.001 |
| and firms respond as in Germany | -0.003 | 0.001 | -0.003 |

The sign turns in France and Italy. With dread at its smaller size the total is negative in every row, so firms then change how large the loss is and not its direction.

**The gap is narrower than I first wrote.** Hochmuth, Merkl and Stüber (2026, working paper) already join Germany's 2005 benefit cut, firms that post vacancies and households with incomplete insurance, in a model of two countries. They leave out differences in wealth among the employed and count consumption only. Ábrahám, Brogueira de Sousa, Marimon and Mayr (2023) have the wealth and 16 euro area countries, with job offers at fixed rates. Landais, Michaillat and Saez (2018) allow a cost of being out of work beyond income. In my searches I found no model that adds dread and belonging to hiring that responds, so the wellbeing side is the contribution and hiring alone is not.

**It respects what is settled.** The interest rate stays fixed. Nothing is recalibrated, because the firm side is set so that today's policy returns version 2.1 exactly. It was also the step after version 2 in my October roadmap.

## Is hiring enough? (29 December 2026, answered: no)

No, in my view. It changes what policy does and leaves the household side as it is, and the household side is where version 2.1 misses the evidence.

| Miss, France with G alone, saving accounts counted | Version 2.1 | Evidence | Does hiring help? |
|---|---|---|---|
| Fall in spending, six months after a job loss | 16.7 per cent | 11.3 | no |
| Cut per euro of income lost, quarter with the least cash | 0.58 | 0.56 | already close |
| Cut per euro of income lost, quarter with the most cash | 0.78 | 0.19 | no |
| Spent from a windfall in 12 months | 0.47 | 0.33 | no |
| Median savings, share of a year's median income | 0.146 (after the inactivity and exit corrections) | 0.286 | no |

**The excess sits with households that have savings.** The model's households with the least cash behave as in the French accounts. Those with the most cut about four times too much, and the diagnosis puts nine tenths of their cut down to news about the future and not to a lack of cash (run 52462369641). In the accounts they draw on savings instead. Denmark shows the same pattern, with spending covering about 10 per cent of the income lost among households with high liquid assets (Andersen and co-authors 2023). The groups are not sorted in exactly the same way in the model and the studies.

**What has been ruled out.** A spread of patience was tested on an earlier annual version in October. With the share of households with little cash held fixed, it lowered the French fall from 15.2 to 13.8 per cent at most (run 37675865482). Housing, better exits and beliefs did not close the gap either.

**The candidate left.** Ganong and Noel (2019) follow spending month by month through a jobless spell. A model of patient households alone fits it poorly, and a mix does far better, with about a quarter of households putting too much weight on the present. The authors of the French study name the same behaviour as one possible reason why spending falls slowly at first. It has not been tried in this model. The share is a United States estimate, and it could raise spending from windfalls, which is already too high.

## What it will not do

It does not fix the fall in spending after a job loss, which stays at 16.7 per cent against 11.3 in France. Three attempts did not close that gap: [housing](paper/sage_v3_scope.md), [better labour data](paper/sage_v2_job_loss_check.md) and [beliefs](paper/sage_v2_beliefs_check.md). Results that rest on it, dread above all, are reported at both sizes as they are now.

## The design

| Part | Version 2.1 | Version 3 | Source |
|---|---|---|---|
| Chance of finding work | depends on search effort | effort times how many jobs there are for each job seeker | Krusell, Mukoyama and Şahin (2010) |
| Hiring | none | firms hire until the last worker covers the wage and the cost of recruiting | Landais, Michaillat and Saez (2018) |
| Wages | fixed | fixed in the main case, with a response to benefits as the alternative | Jäger, Schoefer, Young and Zweimüller (2020) |
| Budget | a first-round cost shown beside the result | the tax closes it, longer spells included | version 2.1's tax |
| Households, dimensions, interest rate | version 2.1 | unchanged | |

**The main case is scarce jobs with fixed wages.** Three findings support it. Wages in Austria moved by less than one cent for each extra dollar of benefits, and a response above three cents is rejected. French reservation wages did not move with longer benefits (Le Barbanchon, Rathelot and Roulet 2019). In a French experiment, help for some job seekers came partly at the expense of others, above all where jobs were scarce (Crépon and co-authors 2013). The German result goes the other way, so it is carried through every table as the second case and not hidden in an appendix.

| Parameter | Value or moment | Status |
|---|---|---|
| Response of matches to unemployment | France 0.52, Germany 0.68 (Burda and Wyplosz 1994, in Petrongolo and Pissarides 2001) | In hand, but the data end in 1993 |
| The same, Italy | the survey's range, 0.5 to 0.7 | a transfer, flagged |
| Vacancy rate, 2019 | 2.2, 3.3 and 1.4 per cent (Eurostat `jvs_a_rate_r2`) | in hand, coverage of small firms to check |
| Cost of recruiting | a published share of labour costs, 2.5 per cent in the United States | European figure to find |
| How fast the value of an extra worker falls | fitted to the Austrian result | a transfer to all three countries, flagged |
| Response of wages to benefits, second case | fitted to the German result | a transfer to France and Italy, flagged |

## Stages and stop rules

The lines are set now, before any run.

| Stage | Work | Go on only if |
|---|---|---|
| **0. Does it matter?** | The table above done properly on the model's own flows, with the parameters read at source. No household is solved again. | In at least one country, the benefit result changes sign or moves by more than half between the two cases, and every parameter has a source or a moment |
| **1. The firm side** | France with G alone, on GitHub | Today's policy returns version 2.1 to six decimals, there is one equilibrium, and both published responses can be reproduced within a tenth |
| **2. France, G and A** | Benefits up 10 per cent and job loss up 25 per cent, with the budget closed | The tests below hold |
| **3. Germany, Italy, then S and E** | The same scenarios | Each dimension switched off returns the model without it exactly |
| **4. Release** | Results, note and notebook page | Version 2.1's results are confirmed, or the changes are reported |

**Tests, none of them used in the fit**

| Test | Pass |
|---|---|
| The French experiment: help for a share of job seekers lowers job finding among the others | right sign in the main case, and a larger effect when jobs are scarcer |
| Germany's benefit cut of 2005 | unemployment falls by between 0.7 points, the direct effect alone (Price 2026), and 2.2, the full effect (Hochmuth and co-authors) |
| Vacancies and unemployment | move in opposite directions when hiring falls, by a size compared with the data |

If stage 0 fails, version 3 stops with nothing built. If the French experiment has the wrong sign, the main case is wrong for France and the pilot stops. No line moves after a run has been seen.

**Computing.** The household side is solved at a few values of the chance of finding work, in parallel on GitHub, and the equilibrium is read between them and then checked with one full solve. With G alone a solve takes about an hour. With all of G, S and A it takes three and a half to four and a half, which is why S comes last.

## What could go wrong

1. The two main responses come from Austria and Germany, and neither is French or Italian. The results may end as a range and not a number.
2. The Austrian reform covered older workers in some regions for a few years. A lasting national reform could work differently, and the authors expect the effect to be larger in the short run.
3. The matching estimates are old.
4. The total effect of benefits is small in every case, so the finding may be that its sign cannot be settled. That would still correct what version 2.1 suggests.

## Candidates I set aside

| Candidate | In the literature | Why not first |
|---|---|---|
| Lasting pay losses after a job loss | Bertheau and co-authors (2023), seven countries, France and Italy among them | It would make the fall in spending larger, and Germany is not covered. The best second step, since it bears on what job loss costs in wellbeing. |
| A second earner who can work more | Blundell, Pistaferri and Saporta-Eksten (2016) | Benefits already count the partner's income. A choice of hours for two people is a new model. |
| Wealth at the top | Returns that differ between people (Fagereng, Guiso, Malacrino and Pistaferri 2020) | A real miss, with little bearing on job loss or the dimensions. |
| Paths over time | Auclert, Bardóczy, Rognlie and Straub (2021) | Follows naturally once firms respond. |
| An interest rate set within the model | | I keep it fixed, for the reasons in the [model note](paper/sage_v2_note.pdf). |

## References

I have read the relevant parts of the papers marked with a star. For the others I have seen only the abstract or a summary so far, and each is to be read at source in stage 0.

* Ábrahám, Á., Brogueira de Sousa, J., Marimon, R. and Mayr, L. (2023). On the design of a European Unemployment Insurance System. *European Economic Review*, 156, 104469. (star)
* Andersen, A. L., Jensen, A. S., Johannesen, N., Kreiner, C. T., Leth-Petersen, S. and Sheridan, A. (2023). How do households respond to job loss? Lessons from multiple high-frequency datasets. *American Economic Journal: Applied Economics*, 15(4), 1-29. (star)
* Auclert, A., Bardóczy, B., Rognlie, M. and Straub, L. (2021). Using the sequence-space Jacobian to solve and estimate heterogeneous-agent models. *Econometrica*, 89(5), 2375-2408.
* Bertheau, A. and co-authors (2023). The unequal consequences of job loss across countries. *American Economic Review: Insights*, 5(3), 393-408.
* Blundell, R., Pistaferri, L. and Saporta-Eksten, I. (2016). Consumption inequality and family labor supply. *American Economic Review*, 106(2), 387-435.
* Crépon, B., Duflo, E., Gurgand, M., Rathelot, R. and Zamora, P. (2013). Do labor market policies have displacement effects? Evidence from a clustered randomized experiment. *Quarterly Journal of Economics*, 128(2), 531-580.
* Fagereng, A., Guiso, L., Malacrino, D. and Pistaferri, L. (2020). Heterogeneity and persistence in returns to wealth. *Econometrica*, 88(1), 115-170.
* Ganong, P. and Noel, P. (2019). Consumer spending during unemployment: positive and normative implications. *American Economic Review*, 109(7), 2383-2424. (star)
* Hochmuth, B., Kohlbrecher, B., Merkl, C. and Gartner, H. (2021). Hartz IV and the decline of German unemployment: a macroeconomic evaluation. *Journal of Economic Dynamics and Control*. (star, in the 2019 working version, IZA DP 12260. A later version puts firms' share at about 41 per cent, which I have still to read.)
* Hochmuth, B., Merkl, C. and Stüber, H. (2026). Incomplete insurance and open-economy spillovers of labor market reforms. Working paper, August 2026. (star, abstract and introduction)
* Jäger, S., Schoefer, B., Young, S. and Zweimüller, J. (2020). Wages and the value of nonemployment. *Quarterly Journal of Economics*, 135(4), 1905-1963.
* Krusell, P., Mukoyama, T. and Şahin, A. (2010). Labour-market matching with precautionary savings and aggregate fluctuations. *Review of Economic Studies*, 77(4), 1477-1507.
* Lalive, R., Landais, C. and Zweimüller, J. (2015). Market externalities of large unemployment insurance extension programs. *American Economic Review*, 105(12), 3564-3596. (star, in the 2013 working version, IZA DP 7650, where the figure is 0.265. The published figure is to check.)
* Landais, C., Michaillat, P. and Saez, E. (2018). A macroeconomic approach to optimal unemployment insurance: theory. *American Economic Journal: Economic Policy*, 10(2), 152-181. (star)
* Le Barbanchon, T., Rathelot, R. and Roulet, A. (2019). Unemployment insurance and reservation wages: evidence from administrative data. *Journal of Public Economics*, 171.
* Petrongolo, B. and Pissarides, C. A. (2001). Looking into the black box: a survey of the matching function. *Journal of Economic Literature*, 39(2), 390-431. (star)
* Price, B. M. (2026). The duration and wage effects of long-term unemployment benefits: evidence from Germany's Hartz IV reform. *Review of Economic Studies*. (star, abstract and introduction)
